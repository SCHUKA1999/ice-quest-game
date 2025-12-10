from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import random

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# 📍 Локации с животными и фоном
LOCATIONS = {
    1: {
        'id': 1,
        'name': 'Научный лагерь',
        'description': 'База полярной экспедиции на краю льдов',
        'background': 'camp_bg',
        'sky_color': '#4A90E2',
        'ground_color': '#7C4D2F',
        'animals': [
            {'type': 'scientist', 'x': 300, 'y': 320, 'width': 40, 'height': 60},
            {'type': 'scientist', 'x': 600, 'y': 310, 'width': 40, 'height': 60},
            {'type': 'dog', 'x': 450, 'y': 340, 'width': 50, 'height': 40}
        ],
        'tasks': [
            {'id': 'task1_1', 'name': 'Проверить оборудование', 'completed': False, 'type': 'equipment'},
            {'id': 'task1_2', 'name': 'Изучить карту местности', 'completed': False, 'type': 'navigation'},
            {'id': 'task1_3', 'name': 'Подготовить снаряжение', 'completed': False, 'type': 'preparation'}
        ],
        'collectibles': [
            {'x': 200, 'y': 320, 'type': 'compass', 'collected': False, 'color': '#FF9800'},
            {'x': 500, 'y': 310, 'type': 'map', 'collected': False, 'color': '#4CAF50'},
            {'x': 800, 'y': 315, 'type': 'binoculars', 'collected': False, 'color': '#2196F3'}
        ],
        'obstacles': [
            {'x': 300, 'y': 350, 'width': 80, 'height': 60, 'type': 'tent', 'color': '#FF5722'},
            {'x': 600, 'y': 340, 'width': 100, 'height': 50, 'type': 'generator', 'color': '#607D8B'},
            {'x': 900, 'y': 330, 'width': 90, 'height': 70, 'type': 'radio', 'color': '#795548'}
        ],
        'weather': 'Ясно',
        'temperature': '-15°C',
        'completed': False,
        'unlocked': True
    },
    2: {
        'id': 2,
        'name': 'Ледяное поле',
        'description': 'Бескрайние льды Арктики с ледяными торосами',
        'background': 'ice_field_bg',
        'sky_color': '#87CEEB',
        'ground_color': '#E0F7FA',
        'animals': [
            {'type': 'seal', 'x': 250, 'y': 330, 'width': 60, 'height': 40},
            {'type': 'seal', 'x': 550, 'y': 325, 'width': 60, 'height': 40},
            {'type': 'seal', 'x': 850, 'y': 328, 'width': 60, 'height': 40}
        ],
        'tasks': [
            {'id': 'task2_1', 'name': 'Найти следы тюленей', 'completed': False, 'type': 'seal_tracks'},
            {'id': 'task2_2', 'name': 'Измерить толщину льда', 'completed': False, 'type': 'ice_measure'},
            {'id': 'task2_3', 'name': 'Собрать образцы', 'completed': False, 'type': 'samples'}
        ],
        'collectibles': [
            {'x': 250, 'y': 320, 'type': 'seal_fur', 'collected': False, 'color': '#A1887F'},
            {'x': 550, 'y': 310, 'type': 'ice_core', 'collected': False, 'color': '#29B6F6'},
            {'x': 850, 'y': 315, 'type': 'thermometer', 'collected': False, 'color': '#F44336'}
        ],
        'obstacles': [
            {'x': 200, 'y': 350, 'width': 100, 'height': 70, 'type': 'iceberg1', 'color': '#B3E5FC'},
            {'x': 500, 'y': 340, 'width': 120, 'height': 90, 'type': 'iceberg2', 'color': '#81D4FA'},
            {'x': 800, 'y': 330, 'width': 110, 'height': 80, 'type': 'iceberg3', 'color': '#4FC3F7'}
        ],
        'weather': 'Снег',
        'temperature': '-25°C',
        'completed': False,
        'unlocked': False
    },
    3: {
        'id': 3,
        'name': 'Бухта китов',
        'description': 'Глубоководная бухта с богатой морской жизнью',
        'background': 'whale_bay_bg',
        'sky_color': '#1E88E5',
        'ground_color': '#1565C0',
        'animals': [
            {'type': 'whale', 'x': 300, 'y': 200, 'width': 120, 'height': 60},
            {'type': 'whale', 'x': 700, 'y': 220, 'width': 120, 'height': 60},
            {'type': 'seal', 'x': 500, 'y': 330, 'width': 60, 'height': 40}
        ],
        'tasks': [
            {'id': 'task3_1', 'name': 'Записать песни китов', 'completed': False, 'type': 'whale_songs'},
            {'id': 'task3_2', 'name': 'Собрать планктон', 'completed': False, 'type': 'plankton'},
            {'id': 'task3_3', 'name': 'Проверить чистоту воды', 'completed': False, 'type': 'water_test'}
        ],
        'collectibles': [
            {'x': 220, 'y': 320, 'type': 'water_sample', 'collected': False, 'color': '#00BCD4'},
            {'x': 520, 'y': 310, 'type': 'plankton_jar', 'collected': False, 'color': '#4CAF50'},
            {'x': 820, 'y': 315, 'type': 'recorder', 'collected': False, 'color': '#9C27B0'}
        ],
        'obstacles': [
            {'x': 250, 'y': 350, 'width': 90, 'height': 60, 'type': 'buoy', 'color': '#FF9800'},
            {'x': 550, 'y': 340, 'width': 80, 'height': 70, 'type': 'research_boat', 'color': '#795548'},
            {'x': 850, 'y': 330, 'width': 70, 'height': 90, 'type': 'ice_floe', 'color': '#B3E5FC'}
        ],
        'weather': 'Туман',
        'temperature': '-10°C',
        'completed': False,
        'unlocked': False
    },
    4: {
        'id': 4,
        'name': 'Медвежья тропа',
        'description': 'Опасный путь через снежные долины',
        'background': 'bear_trail_bg',
        'sky_color': '#90CAF9',
        'ground_color': '#FFFFFF',
        'animals': [
            {'type': 'polar_bear', 'x': 200, 'y': 320, 'width': 80, 'height': 60},
            {'type': 'polar_bear', 'x': 600, 'y': 310, 'width': 80, 'height': 60},
            {'type': 'arctic_fox', 'x': 400, 'y': 340, 'width': 50, 'height': 40}
        ],
        'tasks': [
            {'id': 'task4_1', 'name': 'Найти медвежью берлогу', 'completed': False, 'type': 'bear_den'},
            {'id': 'task4_2', 'name': 'Установить фотоловушки', 'completed': False, 'type': 'camera_trap'},
            {'id': 'task4_3', 'name': 'Собрать биоматериалы', 'completed': False, 'type': 'samples'}
        ],
        'collectibles': [
            {'x': 230, 'y': 320, 'type': 'bear_track', 'collected': False, 'color': '#8D6E63'},
            {'x': 530, 'y': 310, 'type': 'camera', 'collected': False, 'color': '#607D8B'},
            {'x': 830, 'y': 315, 'type': 'fur_sample', 'collected': False, 'color': '#FFFFFF'}
        ],
        'obstacles': [
            {'x': 220, 'y': 350, 'width': 70, 'height': 80, 'type': 'snow_drift', 'color': '#FFFFFF'},
            {'x': 520, 'y': 340, 'width': 90, 'height': 60, 'type': 'frozen_tree', 'color': '#8D6E63'},
            {'x': 820, 'y': 330, 'width': 80, 'height': 70, 'type': 'ice_cave', 'color': '#B3E5FC'}
        ],
        'weather': 'Метель',
        'temperature': '-30°C',
        'completed': False,
        'unlocked': False
    },
    5: {
        'id': 5,
        'name': 'Полярная станция',
        'description': 'Заброшенная научная станция с секретами',
        'background': 'polar_station_bg',
        'sky_color': '#546E7A',
        'ground_color': '#37474F',
        'animals': [
            {'type': 'scientist', 'x': 300, 'y': 320, 'width': 40, 'height': 60},
            {'type': 'arctic_fox', 'x': 600, 'y': 340, 'width': 50, 'height': 40},
            {'type': 'seal', 'x': 900, 'y': 330, 'width': 60, 'height': 40}
        ],
        'tasks': [
            {'id': 'task5_1', 'name': 'Восстановить энергию', 'completed': False, 'type': 'power'},
            {'id': 'task5_2', 'name': 'Найти архив данных', 'completed': False, 'type': 'data'},
            {'id': 'task5_3', 'name': 'Отправить сигнал', 'completed': False, 'type': 'signal'}
        ],
        'collectibles': [
            {'x': 240, 'y': 320, 'type': 'generator_part', 'collected': False, 'color': '#FFC107'},
            {'x': 540, 'y': 310, 'type': 'data_drive', 'collected': False, 'color': '#673AB7'},
            {'x': 840, 'y': 315, 'type': 'radio_parts', 'collected': False, 'color': '#2196F3'}
        ],
        'obstacles': [
            {'x': 230, 'y': 350, 'width': 100, 'height': 90, 'type': 'station', 'color': '#455A64'},
            {'x': 530, 'y': 340, 'width': 80, 'height': 110, 'type': 'antenna', 'color': '#78909C'},
            {'x': 830, 'y': 330, 'width': 90, 'height': 80, 'type': 'solar_panel', 'color': '#FF9800'}
        ],
        'weather': 'Полярная ночь',
        'temperature': '-40°C',
        'completed': False,
        'unlocked': False
    }
}

# Состояние игры
game_state = {
    'player': {
        'x': 400,
        'y': 300,
        'width': 60,
        'height': 100,
        'speed': 8,
        'direction': 'right',
        'is_moving': False,
        'animation_frame': 0,
        'inventory': [],
        'health': 100,
        'energy': 100,
        'warmth': 80
    },
    'current_location': 1,
    'previous_location': None,
    'locations': LOCATIONS,
    'game_completed': False,
    'stats': {
        'tasks_completed': 0,
        'total_tasks': 15,
        'locations_unlocked': 1,
        'score': 0,
        'time_played': 0,
        'items_collected': 0
    }
}

# Маршруты API
@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/game-state', methods=['GET'])
def get_game_state():
    """Получение текущего состояния игры"""
    return jsonify(game_state)

@app.route('/api/move-player', methods=['POST'])
def move_player():
    """Движение игрока"""
    data = request.json
    
    if not data or 'direction' not in data:
        return jsonify({'error': 'No direction specified'}), 400
    
    direction = data['direction']
    player = game_state['player']
    current_loc = game_state['current_location']
    
    player['direction'] = direction
    player['is_moving'] = True
    player['animation_frame'] = (player['animation_frame'] + 1) % 4
    
    # Двигаем игрока
    if direction == 'left':
        player['x'] = max(0, player['x'] - player['speed'])
        
        # Проверяем переход на предыдущую локацию
        if player['x'] <= 50 and game_state['previous_location'] is not None:
            return change_location(game_state['previous_location'], 'left')
            
    elif direction == 'right':
        player['x'] = min(1200, player['x'] + player['speed'])
        
        # Проверяем переход на следующую локацию
        current_location_data = game_state['locations'][current_loc]
        if player['x'] >= 1100:
            all_tasks_completed = all(task['completed'] for task in current_location_data['tasks'])
            
            if all_tasks_completed and current_loc < 5:
                next_loc = current_loc + 1
                game_state['locations'][next_loc]['unlocked'] = True
                return change_location(next_loc, 'right')
            elif all_tasks_completed and current_loc == 5:
                game_state['game_completed'] = True
            else:
                player['x'] = 1100
                return jsonify({
                    'game_state': game_state,
                    'message': 'Сначала выполните все задания!',
                    'blocked': True
                })
    
    check_collisions()
    collected = check_collectibles()
    
    response = {
        'game_state': game_state,
        'collected': collected
    }
    
    return jsonify(response)

def change_location(new_location_id, direction):
    """Смена локации"""
    new_location = game_state['locations'][new_location_id]
    
    if not new_location['unlocked']:
        return jsonify({
            'game_state': game_state,
            'message': 'Эта локация ещё не открыта!',
            'blocked': True
        })
    
    game_state['previous_location'] = game_state['current_location']
    game_state['current_location'] = new_location_id
    
    player = game_state['player']
    if direction == 'right':
        player['x'] = 50
    else:
        player['x'] = 1100
    
    player['is_moving'] = False
    
    response = {
        'game_state': game_state,
        'message': f'Вы перешли в локацию: {new_location["name"]}',
        'location_changed': True
    }
    
    return jsonify(response)

@app.route('/api/collect-item', methods=['POST'])
def collect_item():
    """Сбор предмета"""
    data = request.json
    
    if not data or 'item_id' not in data:
        return jsonify({'error': 'No item specified'}), 400
    
    item_id = data['item_id']
    current_loc = game_state['current_location']
    location_data = game_state['locations'][current_loc]
    
    for collectible in location_data['collectibles']:
        if str(collectible['type']) == item_id and not collectible['collected']:
            collectible['collected'] = True
            
            game_state['player']['inventory'].append({
                'type': collectible['type'],
                'color': collectible['color'],
                'location': current_loc
            })
            
            game_state['stats']['items_collected'] += 1
            game_state['stats']['score'] += 50
            
            check_task_completion()
            
            return jsonify({
                'game_state': game_state,
                'message': f'Предмет собран! +50 очков',
                'inventory_added': True
            })
    
    return jsonify({'error': 'Item not found'}), 404

def check_task_completion():
    """Проверка выполнения заданий"""
    current_loc = game_state['current_location']
    location_data = game_state['locations'][current_loc]
    
    for task in location_data['tasks']:
        if not task['completed']:
            required_items = get_required_items_for_task(task['type'])
            collected_items = [c['type'] for c in location_data['collectibles'] if c['collected']]
            
            if all(item in collected_items for item in required_items):
                task['completed'] = True
                game_state['stats']['tasks_completed'] += 1
    
    all_tasks_completed = all(task['completed'] for task in location_data['tasks'])
    if all_tasks_completed and not location_data['completed']:
        location_data['completed'] = True
        game_state['stats']['locations_unlocked'] += 1
        game_state['stats']['score'] += 500

def get_required_items_for_task(task_type):
    """Получение предметов, необходимых для задания"""
    task_requirements = {
        'equipment': ['compass', 'binoculars'],
        'navigation': ['map'],
        'preparation': ['compass', 'map'],
        'seal_tracks': ['seal_fur'],
        'ice_measure': ['thermometer'],
        'samples': ['ice_core'],
        'whale_songs': ['recorder'],
        'plankton': ['plankton_jar'],
        'water_test': ['water_sample'],
        'bear_den': ['bear_track'],
        'camera_trap': ['camera'],
        'power': ['generator_part'],
        'data': ['data_drive'],
        'signal': ['radio_parts']
    }
    
    return task_requirements.get(task_type, [])

def check_collisions():
    """Проверка столкновений"""
    player = game_state['player']
    current_loc = game_state['current_location']
    location_data = game_state['locations'][current_loc]
    
    for obstacle in location_data['obstacles']:
        if (player['x'] < obstacle['x'] + obstacle['width'] and
            player['x'] + player['width'] > obstacle['x'] and
            player['y'] < obstacle['y'] + obstacle['height'] and
            player['y'] + player['height'] > obstacle['y']):
            
            if player['direction'] == 'right':
                player['x'] = obstacle['x'] - player['width']
            elif player['direction'] == 'left':
                player['x'] = obstacle['x'] + obstacle['width']
            break

def check_collectibles():
    """Проверка сбора предметов"""
    player = game_state['player']
    current_loc = game_state['current_location']
    location_data = game_state['locations'][current_loc]
    
    collected_items = []
    
    for collectible in location_data['collectibles']:
        if not collectible['collected']:
            player_center_x = player['x'] + player['width'] / 2
            player_center_y = player['y'] + player['height'] / 2
            item_center_x = collectible['x'] + 15
            item_center_y = collectible['y'] + 15
            
            distance = ((player_center_x - item_center_x) ** 2 + 
                       (player_center_y - item_center_y) ** 2) ** 0.5
            
            if distance < 50:
                collectible['collected'] = True
                collected_items.append(collectible['type'])
                
                game_state['player']['inventory'].append({
                    'type': collectible['type'],
                    'color': collectible['color'],
                    'location': current_loc
                })
                
                game_state['stats']['items_collected'] += 1
                game_state['stats']['score'] += 50
    
    if collected_items:
        check_task_completion()
    
    return collected_items

@app.route('/api/reset', methods=['POST'])
def reset_game():
    """Сброс игры"""
    global game_state
    
    for loc_id in LOCATIONS:
        LOCATIONS[loc_id]['unlocked'] = (loc_id == 1)
        LOCATIONS[loc_id]['completed'] = False
        for task in LOCATIONS[loc_id]['tasks']:
            task['completed'] = False
        for collectible in LOCATIONS[loc_id]['collectibles']:
            collectible['collected'] = False
    
    game_state = {
        'player': {
            'x': 400,
            'y': 300,
            'width': 60,
            'height': 100,
            'speed': 8,
            'direction': 'right',
            'is_moving': False,
            'animation_frame': 0,
            'inventory': [],
            'health': 100,
            'energy': 100,
            'warmth': 80
        },
        'current_location': 1,
        'previous_location': None,
        'locations': LOCATIONS,
        'game_completed': False,
        'stats': {
            'tasks_completed': 0,
            'total_tasks': 15,
            'locations_unlocked': 1,
            'score': 0,
            'time_played': 0,
            'items_collected': 0
        }
    }
    
    return jsonify(game_state)

if __name__ == '__main__':
    print("🎮 Запуск игры с животными и локациями...")
    print("🐻‍❄️ 5 локаций с уникальными животными")
    print("🌐 Игра доступна по адресу: http://localhost:5000")
    app.run(debug=True, port=5000)