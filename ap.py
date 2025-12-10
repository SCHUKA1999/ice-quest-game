from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import os

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Состояние игры
game_state = {
    'player': {
        'x': 400,  # Начальная позиция X
        'y': 300,  # Начальная позиция Y
        'width': 60,
        'height': 100,
        'speed': 8,
        'direction': 'right',  # 'left' или 'right'
        'is_moving': False,
        'animation_frame': 0
    },
    'environment': {
        'temperature': -10,
        'ice_coverage': 75,
        'day': 0
    },
    'obstacles': [
        {'x': 200, 'y': 350, 'width': 50, 'height': 80, 'type': 'iceberg'},
        {'x': 600, 'y': 350, 'width': 70, 'height': 60, 'type': 'iceberg'},
        {'x': 800, 'y': 320, 'width': 40, 'height': 100, 'type': 'rock'}
    ],
    'collectibles': [
        {'x': 300, 'y': 320, 'type': 'fish', 'collected': False},
        {'x': 500, 'y': 310, 'type': 'seal', 'collected': False},
        {'x': 700, 'y': 315, 'type': 'research', 'collected': False}
    ]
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
    move_amount = data.get('amount', game_state['player']['speed'])
    
    player = game_state['player']
    
    # Обновляем направление
    player['direction'] = direction
    player['is_moving'] = True
    
    # Анимация
    player['animation_frame'] = (player['animation_frame'] + 1) % 4
    
    # Двигаем игрока
    if direction == 'left':
        player['x'] = max(0, player['x'] - move_amount)
    elif direction == 'right':
        player['x'] = min(1200, player['x'] + move_amount)
    
    # Проверяем столкновения
    check_collisions()
    
    # Проверяем сбор предметов
    check_collectibles()
    
    # Обновляем день (просто для примера)
    if player['animation_frame'] == 0:
        game_state['environment']['day'] += 0.1
    
    return jsonify(game_state)

@app.route('/api/stop-player', methods=['POST'])
def stop_player():
    """Остановка игрока"""
    game_state['player']['is_moving'] = False
    game_state['player']['animation_frame'] = 0
    return jsonify(game_state)

@app.route('/api/reset', methods=['POST'])
def reset_game():
    """Сброс игры"""
    global game_state
    game_state = {
        'player': {
            'x': 400,
            'y': 300,
            'width': 60,
            'height': 100,
            'speed': 8,
            'direction': 'right',
            'is_moving': False,
            'animation_frame': 0
        },
        'environment': {
            'temperature': -10,
            'ice_coverage': 75,
            'day': 0
        },
        'obstacles': [
            {'x': 200, 'y': 350, 'width': 50, 'height': 80, 'type': 'iceberg'},
            {'x': 600, 'y': 350, 'width': 70, 'height': 60, 'type': 'iceberg'},
            {'x': 800, 'y': 320, 'width': 40, 'height': 100, 'type': 'rock'}
        ],
        'collectibles': [
            {'x': 300, 'y': 320, 'type': 'fish', 'collected': False},
            {'x': 500, 'y': 310, 'type': 'seal', 'collected': False},
            {'x': 700, 'y': 315, 'type': 'research', 'collected': False}
        ]
    }
    return jsonify(game_state)

def check_collisions():
    """Проверка столкновений игрока с препятствиями"""
    player = game_state['player']
    
    for obstacle in game_state['obstacles']:
        # Простая проверка пересечения прямоугольников
        if (player['x'] < obstacle['x'] + obstacle['width'] and
            player['x'] + player['width'] > obstacle['x'] and
            player['y'] < obstacle['y'] + obstacle['height'] and
            player['y'] + player['height'] > obstacle['y']):
            
            # Отталкиваем игрока от препятствия
            if player['direction'] == 'right':
                player['x'] = obstacle['x'] - player['width']
            elif player['direction'] == 'left':
                player['x'] = obstacle['x'] + obstacle['width']
            break

def check_collectibles():
    """Проверка сбора предметов"""
    player = game_state['player']
    
    for collectible in game_state['collectibles']:
        if not collectible['collected']:
            if (player['x'] < collectible['x'] + 30 and
                player['x'] + player['width'] > collectible['x'] and
                player['y'] < collectible['y'] + 30 and
                player['y'] + player['height'] > collectible['y']):
                
                collectible['collected'] = True
                # Можно добавить очки или другие эффекты

if __name__ == '__main__':
    print("🎮 Запуск игры с персонажем...")
    print("👤 Управление: стрелки влево/вправо")
    print("🌐 Игра доступна по адресу: http://localhost:5000")
    app.run(debug=True, port=5000)