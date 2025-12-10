// 🌈 Конфигурация
const API_URL = 'http://localhost:5000/api';
let gameState = {};
let keysPressed = {};
let animationId = null;
let lastUpdate = 0;
const UPDATE_INTERVAL = 16; // ~60 FPS
let gameClockInterval = null;
let particles = [];

// 🎨 Эмодзи для партиклов
const particleEmojis = ['❄️', '✨', '💎', '🌟', '⚡', '💫', '🎇', '🔮'];

// 🎮 Загрузка игры
document.addEventListener('DOMContentLoaded', async () => {
    console.log('🌈 Загрузка красочной арктической игры...');
    
    await loadGameState();
    createBackgroundParticles();
    setupEventListeners();
    gameLoop();
    startGameClock();
    
    showMessage('🎉 Добро пожаловать в Арктическое Приключение!', 'info');
});

// 📡 Загрузка состояния игры
async function loadGameState() {
    try {
        const response = await fetch(`${API_URL}/game-state`);
        gameState = await response.json();
        updateAllUI();
    } catch (error) {
        console.error('Ошибка загрузки:', error);
        showMessage('🔌 Не удалось подключиться к серверу', 'error');
    }
}

// 🎨 Обновление всего UI
function updateAllUI() {
    updatePlayerStatus();
    updateGameStats();
    updateLocationInfo();
    updateLocationMap();
    updateTasks();
    updateInventory();
    updateAchievements();
    updateGameClock();
}

// 🩺 Обновление статуса игрока
function updatePlayerStatus() {
    const player = gameState.player || {};
    
    // Здоровье
    const health = player.health || 100;
    document.getElementById('health-bar').style.width = `${health}%`;
    document.getElementById('health-value').textContent = `${health}%`;
    
    // Энергия
    const energy = player.energy || 100;
    document.getElementById('energy-bar').style.width = `${energy}%`;
    document.getElementById('energy-value').textContent = `${energy}%`;
    
    // Тепло
    const warmth = player.warmth || 80;
    document.getElementById('warmth-bar').style.width = `${warmth}%`;
    document.getElementById('warmth-value').textContent = `${warmth}%`;
}

// 📊 Обновление статистики
function updateGameStats() {
    const stats = gameState.stats || {};
    
    // Очки
    document.getElementById('score-value').textContent = stats.score || 0;
    
    // Задания
    const tasksCompleted = stats.tasks_completed || 0;
    const totalTasks = stats.total_tasks || 15;
    document.getElementById('tasks-value').textContent = `${tasksCompleted}/${totalTasks}`;
    document.getElementById('tasks-count').textContent = `${tasksCompleted}/${totalTasks}`;
    
    // Локации
    const locationsUnlocked = stats.locations_unlocked || 1;
    document.getElementById('locations-value').textContent = `${locationsUnlocked}/5`;
    
    // Предметы
    const itemsCollected = stats.items_collected || 0;
    document.getElementById('inventory-count').textContent = itemsCollected;
    document.getElementById('items-stats').textContent = `Предметов: ${itemsCollected}`;
}

// 🗺️ Обновление информации о локации
function updateLocationInfo() {
    const currentLocation = gameState.locations?.[gameState.current_location];
    if (!currentLocation) return;
    
    // Название локации
    document.getElementById('current-location-name').textContent = currentLocation.name;
    document.getElementById('location-weather').textContent = `${currentLocation.weather || '❄️'} | ${currentLocation.temperature || '-15°C'}`;
    
    // Прогресс локации
    const completedTasks = currentLocation.tasks?.filter(t => t.completed).length || 0;
    const totalTasks = currentLocation.tasks?.length || 3;
    const progressPercent = (completedTasks / totalTasks) * 100;
    
    document.getElementById('location-progress-bar').style.width = `${progressPercent}%`;
    document.getElementById('location-progress-text').textContent = `${completedTasks}/${totalTasks}`;
}

// 🗺️ Рендер карты локаций
function renderLocationMap() {
    const locationsList = document.getElementById('locations-list');
    locationsList.innerHTML = '';
    
    for (let i = 1; i <= 5; i++) {
        const location = gameState.locations?.[i];
        if (!location) continue;
        
        const locationEl = document.createElement('div');
        locationEl.className = `location-item ${location.completed ? 'completed' : ''} 
                              ${!location.unlocked ? 'locked' : ''}
                              ${gameState.current_location === i ? 'current' : ''}`;
        
        if (location.unlocked) {
            locationEl.addEventListener('click', () => {
                if (gameState.current_location !== i) {
                    moveToLocation(i);
                }
            });
        }
        
        locationEl.innerHTML = `
            <div class="location-icon">${getLocationIcon(i)}</div>
            <div class="location-info">
                <div class="location-name">${location.name}</div>
                <div class="location-status">
                    ${location.completed ? '✅ Завершена' : location.unlocked ? '🔓 Открыта' : '🔒 Закрыта'}
                </div>
            </div>
        `;
        
        locationsList.appendChild(locationEl);
    }
}

// 📝 Обновление заданий
function updateTasks() {
    const tasksList = document.getElementById('tasks-list');
    const currentLocation = gameState.locations?.[gameState.current_location];
    
    if (!currentLocation || !currentLocation.tasks) {
        tasksList.innerHTML = '<div class="no-tasks">Нет заданий</div>';
        return;
    }
    
    tasksList.innerHTML = '';
    
    currentLocation.tasks.forEach(task => {
        const taskEl = document.createElement('div');
        taskEl.className = `task-item ${task.completed ? 'completed' : ''}`;
        taskEl.innerHTML = `
            <div class="task-checkbox ${task.completed ? 'checked' : ''}"></div>
            <div class="task-details">
                <div class="task-name">${task.icon || '📝'} ${task.name}</div>
                <div class="task-type">${task.type || 'Задание'}</div>
            </div>
            <div class="task-points">+${task.points || 100}</div>
        `;
        tasksList.appendChild(taskEl);
    });
}

// 🎒 Обновление инвентаря
function updateInventory() {
    const inventoryGrid = document.getElementById('inventory-grid');
    const inventory = gameState.player?.inventory || [];
    
    if (inventory.length === 0) {
        inventoryGrid.innerHTML = `
            <div class="inventory-empty">
                <i class="fas fa-box-open"></i>
                <p>Инвентарь пуст</p>
            </div>
        `;
        return;
    }
    
    inventoryGrid.innerHTML = '';
    
    // Группируем предметы по типу
    const itemCounts = {};
    inventory.forEach(item => {
        const key = item.type + (item.icon || '');
        if (!itemCounts[key]) {
            itemCounts[key] = {
                type: item.type,
                icon: item.icon,
                color: item.color,
                count: 0
            };
        }
        itemCounts[key].count++;
    });
    
    Object.values(itemCounts).forEach(item => {
        const itemEl = document.createElement('div');
        itemEl.className = 'inventory-item';
        itemEl.style.borderColor = item.color || '#666';
        itemEl.innerHTML = `
            <div class="item-icon" style="color: ${item.color || '#fff'}">${item.icon || '❓'}</div>
            <div class="item-name">×${item.count}</div>
        `;
        
        // Добавляем обработчик клика для использования предмета
        itemEl.addEventListener('click', () => useItem(item.type));
        
        inventoryGrid.appendChild(itemEl);
    });
}

// 🏆 Обновление достижений
function updateAchievements() {
    const achievements = gameState.achievements || {};
    const achievementElements = document.querySelectorAll('.achievement');
    
    achievementElements.forEach(achievement => {
        const achievementTitle = achievement.querySelector('h4').textContent;
        let isUnlocked = false;
        
        // Определяем, какое достижение проверяем
        if (achievementTitle.includes('Первая')) {
            isUnlocked = achievements.first_location || false;
        } else if (achievementTitle.includes('Коллекционер')) {
            isUnlocked = achievements.collector || false;
        } else if (achievementTitle.includes('Исследователь')) {
            isUnlocked = achievements.explorer || false;
        } else if (achievementTitle.includes('Выживальщик')) {
            isUnlocked = achievements.survivor || false;
        } else if (achievementTitle.includes('Мастер')) {
            isUnlocked = achievements.arctic_master || false;
        }
        
        if (isUnlocked) {
            achievement.classList.add('unlocked');
            achievement.classList.remove('locked');
        } else {
            achievement.classList.add('locked');
            achievement.classList.remove('unlocked');
        }
    });
}

// 🕐 Обновление игрового времени
function updateGameClock() {
    const timePlayed = gameState.stats?.time_played || 0;
    const minutes = Math.floor(timePlayed / 60);
    const seconds = timePlayed % 60;
    document.getElementById('time-played').textContent = `Время игры: ${minutes}:${seconds.toString().padStart(2, '0')}`;
}

// ✨ Создание фоновых партиклов
function createBackgroundParticles() {
    const particlesContainer = document.getElementById('bg-particles');
    
    // Создаем 50 партиклов
    for (let i = 0; i < 50; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.textContent = particleEmojis[Math.floor(Math.random() * particleEmojis.length)];
        particle.style.left = `${Math.random() * 100}%`;
        particle.style.top = `${Math.random() * 100}%`;
        particle.style.fontSize = `${Math.random() * 20 + 15}px`;
        particle.style.animationDuration = `${Math.random() * 5 + 3}s`;
        particle.style.animationDelay = `${Math.random() * 2}s`;
        particle.style.opacity = Math.random() * 0.5 + 0.3;
        
        particlesContainer.appendChild(particle);
        particles.push(particle);
    }
}

// ⏰ Запуск игровых часов
function startGameClock() {
    if (gameClockInterval) clearInterval(gameClockInterval);
    
    gameClockInterval = setInterval(() => {
        if (gameState.stats) {
            gameState.stats.time_played = (gameState.stats.time_played || 0) + 1;
            updateGameClock();
        }
    }, 1000);
}

// 🎮 Настройка обработчиков событий
function setupEventListeners() {
    // Клавиатура
    document.addEventListener('keydown', handleKeyDown);
    document.addEventListener('keyup', handleKeyUp);
    
    // Кнопки управления
    document.getElementById('btn-left').addEventListener('mousedown', () => movePlayer('left'));
    document.getElementById('btn-left').addEventListener('touchstart', () => movePlayer('left'));
    
    document.getElementById('btn-right').addEventListener('mousedown', () => movePlayer('right'));
    document.getElementById('btn-right').addEventListener('touchstart', () => movePlayer('right'));
    
    document.getElementById('btn-action').addEventListener('click', performAction);
    
    // Кнопки в карте
    document.getElementById('btn-rest').addEventListener('click', restAtCamp);
    document.getElementById('btn-reset').addEventListener('click', resetGame);
    
    // Отпускание кнопок
    document.getElementById('btn-left').addEventListener('mouseup', stopPlayer);
    document.getElementById('btn-left').addEventListener('touchend', stopPlayer);
    
    document.getElementById('btn-right').addEventListener('mouseup', stopPlayer);
    document.getElementById('btn-right').addEventListener('touchend', stopPlayer);
}

// ⌨️ Обработка нажатия клавиш
function handleKeyDown(event) {
    keysPressed[event.key] = true;
    
    // Движение влево
    if (event.key === 'ArrowLeft' || event.key === 'a' || event.key === 'ф') {
        movePlayer('left');
        event.preventDefault();
    }
    
    // Движение вправо
    if (event.key === 'ArrowRight' || event.key === 'd' || event.key === 'в') {
        movePlayer('right');
        event.preventDefault();
    }
    
    // Действие (пробел)
    if (event.key === ' ' || event.key === 'Spacebar') {
        performAction();
        event.preventDefault();
    }
    
    // Отдых (E)
    if (event.key === 'e' || event.key === 'у') {
        restAtCamp();
        event.preventDefault();
    }
    
    // Перезапуск (R)
    if (event.key === 'r' || event.key === 'к') {
        resetGame();
        event.preventDefault();
    }
}

// 🔓 Обработка отпускания клавиш
function handleKeyUp(event) {
    keysPressed[event.key] = false;
    
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight' || 
        event.key === 'a' || event.key === 'd' ||
        event.key === 'ф' || event.key === 'в') {
        stopPlayer();
    }
}

// 🚶‍♂️ Движение игрока
async function movePlayer(direction) {
    try {
        const response = await fetch(`${API_URL}/move-player`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                direction: direction,
                amount: gameState.player?.speed || 8
            })
        });
        
        const result = await response.json();
        
        if (result.blocked) {
            showMessage(result.message || 'Движение заблокировано', result.message_type || 'error');
            return;
        }
        
        if (result.location_changed) {
            gameState = result.game_state;
            updateAllUI();
            showMessage(result.message || 'Локация изменена', result.message_type || 'success');
            
            // Анимация смены локации
            document.querySelector('.game-container').classList.add('location-transition');
            setTimeout(() => {
                document.querySelector('.game-container').classList.remove('location-transition');
            }, 500);
            
            return;
        }
        
        gameState = result.game_state || result;
        updateAllUI();
        
        // Проверяем, собраны ли предметы
        if (result.collected && result.collected.length > 0) {
            const collectedItems = result.collected.map(item => 
                typeof item === 'object' ? item.icon || item.type : item
            ).join(' ');
            
            showMessage(`🎉 Собрано: ${collectedItems}`, 'success');
        }
        
    } catch (error) {
        console.error('Ошибка движения:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// 🚫 Остановка игрока
async function stopPlayer() {
    try {
        const response = await fetch(`${API_URL}/stop-player`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        gameState = await response.json();
        updateAllUI();
    } catch (error) {
        console.error('Ошибка остановки:', error);
    }
}

// 🗺️ Перемещение на конкретную локацию
async function moveToLocation(locationId) {
    try {
        // Проверяем, можно ли перейти на эту локацию
        const targetLocation = gameState.locations?.[locationId];
        if (!targetLocation || !targetLocation.unlocked) {
            showMessage('Эта локация ещё не открыта!', 'error');
            return;
        }
        
        // Определяем направление перемещения
        const direction = locationId > gameState.current_location ? 'right' : 'left';
        
        // Сохраняем текущую позицию
        const player = gameState.player;
        const originalX = player.x;
        
        // Имитируем движение к границе
        player.x = direction === 'right' ? 1150 : 50;
        
        // Отправляем запрос на смену локации
        const response = await fetch(`${API_URL}/move-player`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                direction: direction,
                amount: 100  // Большое значение для гарантированного перехода
            })
        });
        
        const result = await response.json();
        
        if (result.blocked) {
            // Возвращаем игрока на место
            player.x = originalX;
            showMessage(result.message, 'error');
            return;
        }
        
        gameState = result.game_state || result;
        updateAllUI();
        
        if (result.message) {
            showMessage(result.message, 'success');
        }
        
    } catch (error) {
        console.error('Ошибка перемещения:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// ⭐ Выполнение действия
async function performAction() {
    const currentLocation = gameState.locations?.[gameState.current_location];
    if (!currentLocation) return;
    
    // Проверяем, есть ли собираемые предметы рядом
    const player = gameState.player;
    let closestItem = null;
    let minDistance = Infinity;
    
    currentLocation.collectibles?.forEach(item => {
        if (!item.collected) {
            const playerCenterX = player.x + player.width / 2;
            const playerCenterY = player.y + player.height / 2;
            const itemCenterX = item.x + 15;
            const itemCenterY = item.y + 15;
            
            const distance = Math.sqrt(
                Math.pow(playerCenterX - itemCenterX, 2) + 
                Math.pow(playerCenterY - itemCenterY, 2)
            );
            
            if (distance < 100 && distance < minDistance) {
                minDistance = distance;
                closestItem = item;
            }
        }
    });
    
    if (closestItem) {
        // Пытаемся собрать предмет
        try {
            const response = await fetch(`${API_URL}/collect-item`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    item_id: closestItem.type
                })
            });
            
            const result = await response.json();
            
            if (result.inventory_added) {
                gameState = result.game_state;
                updateAllUI();
                showMessage(result.message || 'Предмет собран!', result.message_type || 'success');
            }
        } catch (error) {
            console.error('Ошибка сбора:', error);
        }
    } else {
        showMessage('Рядом нет предметов для сбора', 'info');
    }
}

// 🛌 Отдых в лагере
async function restAtCamp() {
    try {
        const response = await fetch(`${API_URL}/rest`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        gameState = result.game_state;
        updateAllUI();
        showMessage(result.message || 'Отдых завершен', result.message_type || 'success');
        
    } catch (error) {
        console.error('Ошибка отдыха:', error);
        showMessage('Нельзя отдохнуть здесь', 'warning');
    }
}

// 🎮 Использование предмета
async function useItem(itemType) {
    try {
        const response = await fetch(`${API_URL}/use-item`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                item_type: itemType
            })
        });
        
        const result = await response.json();
        
        gameState = result.game_state;
        updateAllUI();
        showMessage(result.message || 'Предмет использован', result.message_type || 'success');
        
    } catch (error) {
        console.error('Ошибка использования:', error);
        showMessage('Не удалось использовать предмет', 'error');
    }
}

// 🔄 Сброс игры
async function resetGame() {
    if (confirm('Вы уверены, что хотите перезапустить игру? Весь прогресс будет потерян.')) {
        try {
            const response = await fetch(`${API_URL}/reset`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            gameState = await response.json();
            updateAllUI();
            showMessage('🎮 Игра перезапущена! Начинаем заново!', 'success');
        } catch (error) {
            console.error('Ошибка сброса:', error);
            showMessage('Ошибка сброса игры', 'error');
        }
    }
}

// 💬 Показать сообщение
function showMessage(text, type = 'info') {
    const container = document.getElementById('message-container');
    
    const messageEl = document.createElement('div');
    messageEl.className = `message ${type}`;
    
    let icon = '💬';
    switch (type) {
        case 'success': icon = '✅'; break;
        case 'error': icon = '❌'; break;
        case 'warning': icon = '⚠️'; break;
        case 'info': icon = 'ℹ️'; break;
    }
    
    messageEl.innerHTML = `
        <i class="message-icon">${icon}</i>
        <span class="message-text">${text}</span>
    `;
    
    container.appendChild(messageEl);
    
    // Автоматически удаляем через 4 секунды
    setTimeout(() => {
        if (messageEl.parentNode) {
            messageEl.style.opacity = '0';
            messageEl.style.transform = 'translateX(100px)';
            setTimeout(() => messageEl.remove(), 300);
        }
    }, 4000);
}

// 🎨 Получение иконки локации
function getLocationIcon(locationId) {
    switch (locationId) {
        case 1: return '🌅';
        case 2: return '🧊';
        case 3: return '🐋';
        case 4: return '🐻‍❄️';
        case 5: return '🏭';
        default: return '📍';
    }
}

// 🎮 Основной игровой цикл
function gameLoop(timestamp) {
    if (timestamp - lastUpdate >= UPDATE_INTERVAL) {
        render();
        lastUpdate = timestamp;
    }
    
    animationId = requestAnimationFrame(gameLoop);
}

// 🎨 Отрисовка игры
function render() {
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    
    if (!canvas || !ctx) return;
    
    // Очищаем canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Получаем текущую лока
}

// В функции showAnimalFoundMessage добавьте отладку:
console.log("Пытаюсь загрузить картинку:", animal.image);

// И проверим, существует ли файл
const img = new Image();
img.onload = function() {
    console.log("Картинка загружена успешно:", animal.image);
};
img.onerror = function() {
    console.log("ОШИБКА: Картинка не найдена:", animal.image);
    // Показываем fallback
    animal.image = 'https://via.placeholder.com/100/1a3a5f/ffffff?text=' + encodeURIComponent(animal.name);
};
img.src = animal.image;

