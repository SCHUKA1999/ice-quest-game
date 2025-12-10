"""
ЦИФРОВОЙ ДВОЙНИК АРКТИЧЕСКОЙ ЭКОСИСТЕМЫ
Прототип научной симуляции с ИИ-аналитиком
"""

import pygame
import sys
import numpy as np
from datetime import datetime
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
import matplotlib
matplotlib.use('Agg')  # Для использования без GUI
import matplotlib.pyplot as plt
import matplotlib.backends.backend_agg as agg
import warnings
warnings.filterwarnings('ignore')

# Инициализация PyGame
pygame.init()

# Конфигурация
WIDTH, HEIGHT = 1600, 900
FPS = 60
UI_FONT = "assets/fonts/arial.ttf" if sys.platform == "win32" else None

# Цветовая схема
COLORS = {
    # Основные
    'background': (15, 25, 40),
    'panel': (25, 35, 60),
    'panel_light': (35, 45, 80),
    'border': (70, 130, 180),
    
    # Элементы
    'text': (240, 245, 255),
    'text_secondary': (180, 190, 210),
    'text_warning': (255, 180, 100),
    'text_danger': (255, 100, 100),
    'text_success': (100, 255, 150),
    
    # Природные
    'water_deep': (20, 60, 120),
    'water_shallow': (40, 100, 180),
    'ice': (200, 230, 255),
    'ice_melting': (170, 210, 240),
    'land': (80, 120, 80),
    'snow': (245, 245, 255),
    
    # Виды
    'plankton': (100, 255, 200),
    'krill': (255, 200, 100),
    'fish': (255, 150, 50),
    'seal': (180, 180, 200),
    'bear': (255, 255, 255),
    'whale': (100, 150, 200),
    'bird': (200, 200, 100),
    
    # Графики
    'graph_temp': (255, 100, 100),
    'graph_ice': (150, 200, 255),
    'graph_species': (100, 255, 150),
    'graph_pollution': (255, 200, 50)
}

@dataclass
class EcosystemState:
    """Состояние экосистемы в момент времени"""
    timestamp: float
    temperature: float  # °C
    pollution: float    # %
    ice_coverage: float # %
    populations: Dict[str, float]
    events: List[str]
    
    def to_dict(self):
        return asdict(self)

class ScientificModel:
    """Научная модель экосистемы с дифференциальными уравнениями"""
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        """Сброс к начальным условиям"""
        # Параметры среды
        self.temperature = -12.5  # Средняя температура Арктики
        self.pollution = 15.0     # Уровень загрязнения
        self.ice_coverage = 75.0  # Покрытие льдом
        self.sunlight = 0.5       # Инсоляция (0-1)
        self.nutrients = 0.7      # Питательные вещества
        self.co2_level = 410      # Уровень CO2 (ppm)
        
        # Популяции (тыс. особей)
        self.populations = {
            'phytoplankton': 8500,  # Фитопланктон
            'zooplankton': 4200,    # Зоопланктон
            'krill': 2800,          # Криль
            'arctic_cod': 1500,     # Арктическая треска
            'seal': 320,            # Тюлени
            'walrus': 85,           # Моржи
            'beluga': 45,           # Белухи
            'narwhal': 32,          # Нарвалы
            'polar_bear': 28,       # Белые медведи
            'arctic_fox': 65,       # Песцы
            'seabird': 420          # Морские птицы
        }
        
        # Параметры взаимодействия
        self.interaction_matrix = self._create_interaction_matrix()
        
        # История состояний
        self.history: List[EcosystemState] = []
        self.current_time = 0
        self.day_counter = 0
        
        # События
        self.active_events = []
        self.event_log = []
        
        # Статистика
        self.stats = {
            'total_biomass': self._calculate_biomass(),
            'biodiversity_index': self._calculate_biodiversity(),
            'stability_score': 85.0
        }
        
        # Сохраняем начальное состояние
        self._save_state()
    
    def _create_interaction_matrix(self):
        """Создание матрицы взаимодействия видов"""
        # Виды: [фитопланктон, зоопланктон, криль, треска, тюлени, моржи, белухи, нарвалы, медведи, песцы, птицы]
        matrix = np.zeros((11, 11))
        
        # Положительные взаимодействия (пищевые цепочки)
        matrix[1, 0] = 0.3    # Зоопланктон ест фитопланктон
        matrix[2, 1] = 0.2    # Криль ест зоопланктон
        matrix[3, 2] = 0.4    # Треска ест криль
        matrix[4, 3] = 0.3    # Тюлени едят треску
        matrix[8, 4] = 0.5    # Медведи едят тюленей
        matrix[4, 2] = 0.1    # Тюлени едят криль
        matrix[5, 2] = 0.6    # Моржи едят криль
        matrix[6, 2] = 0.7    # Белухи едят криль
        matrix[7, 3] = 0.8    # Нарвалы едят треску
        matrix[10, 2] = 0.3   # Птицы едят криль
        matrix[10, 3] = 0.2   # Птицы едят треску
        matrix[9, 10] = 0.1   # Песцы едят птиц
        
        # Отрицательные взаимодействия (конкуренция)
        matrix[4, 5] = -0.1   # Тюлени конкурируют с моржами
        matrix[6, 7] = -0.1   # Белухи конкурируют с нарвалами
        
        return matrix
    
    def _calculate_biomass(self):
        """Расчет общей биомассы"""
        weights = {
            'phytoplankton': 0.000001,
            'zooplankton': 0.00001,
            'krill': 0.001,
            'arctic_cod': 0.5,
            'seal': 80,
            'walrus': 800,
            'beluga': 1500,
            'narwhal': 1600,
            'polar_bear': 450,
            'arctic_fox': 5,
            'seabird': 1
        }
        
        return sum(self.populations[sp] * weights[sp] for sp in self.populations)
    
    def _calculate_biodiversity(self):
        """Расчет индекса биоразнообразия (Шеннона)"""
        total = sum(self.populations.values())
        if total == 0:
            return 0
        
        proportions = [count/total for count in self.populations.values()]
        return -sum(p * np.log(p) for p in proportions if p > 0)
    
    def _save_state(self):
        """Сохранение текущего состояния в историю"""
        state = EcosystemState(
            timestamp=self.current_time,
            temperature=self.temperature,
            pollution=self.pollution,
            ice_coverage=self.ice_coverage,
            populations=self.populations.copy(),
            events=self.event_log[-5:] if self.event_log else []
        )
        self.history.append(state)
        
        # Ограничиваем историю
        if len(self.history) > 1000:
            self.history = self.history[-1000:]
    
    def update(self, dt, external_influences=None):
        """
        Обновление модели за временной шаг dt (дни)
        
        Args:
            dt: шаг времени в днях
            external_influences: внешние воздействия (температура, загрязнение и т.д.)
        """
        self.current_time += dt
        self.day_counter += dt
        
        # Применяем внешние воздействия
        if external_influences:
            self.temperature += external_influences.get('temperature_delta', 0) * dt
            self.pollution = max(0, min(100, 
                self.pollution + external_influences.get('pollution_delta', 0) * dt))
        
        # Физические процессы
        self._update_physical_processes(dt)
        
        # Биологические процессы
        self._update_biological_processes(dt)
        
        # Генерация случайных событий
        self._generate_random_events(dt)
        
        # Обновление статистики
        self._update_statistics()
        
        # Сохраняем состояние каждые 0.1 дня
        if self.day_counter >= 0.1:
            self._save_state()
            self.day_counter = 0
    
    def _update_physical_processes(self, dt):
        """Обновление физических параметров"""
        # Температурные изменения (сезонность + глобальное потепление)
        season = np.sin(self.current_time * 2 * np.pi / 365)  # Годовая цикличность
        self.temperature += (0.05 * season - 0.002) * dt  # Постепенное потепление
        
        # Влияние температуры на лед
        if self.temperature > -5:
            melt_rate = 0.1 * (self.temperature + 5)
        else:
            melt_rate = -0.05 * (self.temperature + 20)
        
        self.ice_coverage += melt_rate * dt
        self.ice_coverage = max(0, min(100, self.ice_coverage))
        
        # Влияние загрязнения
        if self.pollution > 30:
            self.temperature += 0.01 * (self.pollution - 30) * dt  # Эффект нагрева
        
        # Влияние CO2
        self.temperature += 0.0001 * (self.co2_level - 280) * dt
    
    def _update_biological_processes(self, dt):
        """Обновление биологических популяций"""
        species = list(self.populations.keys())
        populations_array = np.array([self.populations[sp] for sp in species])
        
        # Базовый рост/смертность
        growth_rates = np.array([0.02, 0.015, 0.01, 0.008, 0.005, 
                                0.004, 0.003, 0.003, 0.002, 0.01, 0.006])
        mortality_rates = np.array([0.01, 0.008, 0.006, 0.005, 0.004,
                                   0.003, 0.002, 0.002, 0.001, 0.005, 0.004])
        
        # Влияние среды
        env_factor = np.ones(11)
        env_factor *= (1 - self.pollution / 200)  # Загрязнение
        env_factor[:3] *= (0.5 + self.sunlight)  # Солнце для планктона
        env_factor[8] *= (self.ice_coverage / 100)  # Лёд для медведей
        env_factor[4] *= (self.ice_coverage / 100)  # Лёд для тюленей
        
        # Взаимодействия между видами
        interaction_effect = np.dot(self.interaction_matrix, populations_array) * 0.0001
        
        # Обновление популяций
        for i, sp in enumerate(species):
            current = populations_array[i]
            
            # Логистический рост с ограничениями
            carrying_capacity = {
                'phytoplankton': 10000,
                'zooplankton': 6000,
                'krill': 5000,
                'arctic_cod': 3000,
                'seal': 500,
                'walrus': 150,
                'beluga': 100,
                'narwhal': 70,
                'polar_bear': 50,
                'arctic_fox': 100,
                'seabird': 800
            }[sp]
            
            growth = (growth_rates[i] * env_factor[i] * 
                     (1 - current / carrying_capacity) + interaction_effect[i])
            
            new_pop = current * (1 + (growth - mortality_rates[i]) * dt)
            self.populations[sp] = max(0.1, new_pop)  # Минимум 0.1 для выживания вида
    
    def _generate_random_events(self, dt):
        """Генерация случайных событий"""
        if np.random.random() < 0.001 * dt:  # 0.1% шанс в день
            events = [
                ("🌡️ Аномальная жара", "temperature", 5, 10),
                ("❄️ Холодная волна", "temperature", -8, 15),
                ("🛢️ Разлив нефти", "pollution", 30, 25),
                ("🎣 Массовый вылов рыбы", "arctic_cod", -0.4, 20),
                ("🚢 Туризм увеличился", "pollution", 10, 15),
                ("🌊 Тёплое течение", "temperature", 3, 30),
                ("🧊 Айсберг откололся", "ice_coverage", -5, 5),
                ("🦠 Цветение водорослей", "phytoplankton", 0.5, 10)
            ]
            
            event_name, target, magnitude, duration = events[np.random.randint(len(events))]
            self.active_events.append({
                'name': event_name,
                'target': target,
                'magnitude': magnitude,
                'duration': duration,
                'time_left': duration
            })
            self.event_log.append(f"Событие: {event_name}")
    
    def _update_statistics(self):
        """Обновление статистики"""
        self.stats['total_biomass'] = self._calculate_biomass()
        self.stats['biodiversity_index'] = self._calculate_biodiversity()
        
        # Оценка стабильности
        stability = 100
        if self.pollution > 50:
            stability -= 30
        if self.ice_coverage < 50:
            stability -= 25
        if self.temperature > 0:
            stability -= 20
        
        # Штраф за вымирание видов
        extinct_count = sum(1 for p in self.populations.values() if p < 1)
        stability -= extinct_count * 10
        
        self.stats['stability_score'] = max(0, stability)
    
    def apply_intervention(self, intervention_type, magnitude=1.0):
        """Применение вмешательства игрока"""
        effects = {
            'reduce_pollution': {'pollution_delta': -2 * magnitude},
            'cooling': {'temperature_delta': -0.5 * magnitude},
            'heating': {'temperature_delta': 0.5 * magnitude},
            'add_fish': lambda: self._modify_population('arctic_cod', 200 * magnitude),
            'protect_bears': lambda: self._modify_population('polar_bear', 5 * magnitude),
            'cleanup': {'pollution_delta': -10 * magnitude}
        }
        
        if intervention_type in effects:
            effect = effects[intervention_type]
            if callable(effect):
                effect()
            else:
                # Применяем как внешнее воздействие
                self.update(0.1, effect)
            
            self.event_log.append(f"Вмешательство: {intervention_type}")
            return True
        return False
    
    def _modify_population(self, species, delta):
        """Изменение популяции вида"""
        if species in self.populations:
            self.populations[species] = max(0.1, self.populations[species] + delta)
    
    def get_recent_history(self, points=100):
        """Получение недавней истории для графиков"""
        if len(self.history) < 2:
            return None
        
        recent = self.history[-points:]
        
        data = {
            'time': [s.timestamp for s in recent],
            'temperature': [s.temperature for s in recent],
            'ice': [s.ice_coverage for s in recent],
            'pollution': [s.pollution for s in recent],
            'bear_pop': [s.populations.get('polar_bear', 0) for s in recent],
            'seal_pop': [s.populations.get('seal', 0) for s in recent],
            'total_biomass': [sum(s.populations.values()) for s in recent]
        }
        
        return data
    
    def save_to_file(self, filename):
        """Сохранение состояния в файл"""
        save_data = {
            'temperature': self.temperature,
            'pollution': self.pollution,
            'ice_coverage': self.ice_coverage,
            'populations': self.populations,
            'current_time': self.current_time,
            'stats': self.stats,
            'history': [s.to_dict() for s in self.history[-100:]]  # Сохраняем последние 100 состояний
        }
        
        with open(filename, 'w') as f:
            json.dump(save_data, f, indent=2)
    
    def load_from_file(self, filename):
        """Загрузка состояния из файла"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            self.temperature = data['temperature']
            self.pollution = data['pollution']
            self.ice_coverage = data['ice_coverage']
            self.populations = data['populations']
            self.current_time = data['current_time']
            self.stats = data['stats']
            
            # Восстанавливаем историю
            self.history = []
            for state_dict in data.get('history', []):
                state = EcosystemState(**state_dict)
                self.history.append(state)
            
            self.event_log.append("Состояние загружено из файла")
            return True
        except:
            return False

class AIAnalyst:
    """ИИ-аналитик для интерпретации данных экосистемы"""
    
    def __init__(self):
        self.insights = []
        self.predictions = []
        self.warnings = []
        self.recommendations = []
        self.last_analysis_time = 0
        
    def analyze(self, model: ScientificModel, current_time):
        """Анализ текущего состояния экосистемы"""
        if current_time - self.last_analysis_time < 1.0:  # Анализировать не чаще 1 раза в секунду
            return
        
        self.last_analysis_time = current_time
        self.insights.clear()
        self.predictions.clear()
        self.warnings.clear()
        self.recommendations.clear()
        
        # Анализ температуры
        if model.temperature > 0:
            self.warnings.append("🌡️ Температура выше нуля - ускоренное таяние льда")
            self.predictions.append(f"Лёд растает до {max(0, model.ice_coverage - 20):.0f}% за 30 дней")
        elif model.temperature < -20:
            self.insights.append("❄️ Экстремально низкая температура - замедление биологических процессов")
        
        # Анализ льда
        if model.ice_coverage < 50:
            self.warnings.append("🧊 Критически низкое покрытие льда!")
            self.recommendations.append("Срочно снизьте температуру")
        elif model.ice_coverage < 70:
            self.insights.append("Ледяной покров ниже среднего для Арктики")
        
        # Анализ загрязнения
        if model.pollution > 60:
            self.warnings.append("☢️ Опасный уровень загрязнения!")
            self.recommendations.append("Запустите программу очистки")
        elif model.pollution > 30:
            self.insights.append("Уровень загрязнения требует внимания")
        
        # Анализ видов
        bear_pop = model.populations.get('polar_bear', 0)
        seal_pop = model.populations.get('seal', 0)
        
        if bear_pop < 20:
            self.warnings.append("🐻‍❄️ Популяция белых медведей под угрозой!")
            if seal_pop > 100:
                self.recommendations.append("Защитите медведей от браконьерства")
        
        # Анализ стабильности
        if model.stats['stability_score'] < 50:
            self.warnings.append("⚠️ Экосистема нестабильна!")
            self.recommendations.append("Примите меры для восстановления баланса")
        
        # Анализ трендов
        history = model.get_recent_history(50)
        if history and len(history['temperature']) > 10:
            temp_trend = np.polyfit(history['time'][-10:], history['temperature'][-10:], 1)[0]
            if temp_trend > 0.01:
                self.predictions.append(f"Температура растет: +{temp_trend*365:.1f}°C/год")
        
        # Общие рекомендации
        if not self.recommendations:
            if model.stats['biodiversity_index'] < 1.5:
                self.recommendations.append("Увеличьте биоразнообразие")
            elif model.ice_coverage > 80 and model.pollution < 20:
                self.recommendations.append("Экосистема в хорошем состоянии")
    
    def get_display_text(self):
        """Получение текста для отображения"""
        text_lines = []
        
        if self.warnings:
            text_lines.append("🚨 ПРЕДУПРЕЖДЕНИЯ:")
            text_lines.extend(f"  • {w}" for w in self.warnings[:3])
            text_lines.append("")
        
        if self.insights:
            text_lines.append("🔍 ИНСАЙТЫ:")
            text_lines.extend(f"  • {i}" for i in self.insights[:3])
            text_lines.append("")
        
        if self.predictions:
            text_lines.append("📊 ПРОГНОЗЫ:")
            text_lines.extend(f"  • {p}" for p in self.predictions[:2])
            text_lines.append("")
        
        if self.recommendations:
            text_lines.append("💡 РЕКОМЕНДАЦИИ:")
            text_lines.extend(f"  • {r}" for r in self.recommendations[:3])
        
        return text_lines

class GraphRenderer:
    """Рендерер для научных графиков"""
    
    def __init__(self):
        self.fig_cache = {}
        plt.style.use('dark_background')
    
    def create_temperature_graph(self, history_data):
        """Создание графика температуры"""
        if not history_data or len(history_data['time']) < 2:
            return None
        
        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        fig.patch.set_alpha(0.8)
        
        ax.plot(history_data['time'], history_data['temperature'], 
                color=COLORS['graph_temp'], linewidth=2)
        ax.fill_between(history_data['time'], history_data['temperature'], 
                       alpha=0.3, color=COLORS['graph_temp'])
        
        ax.set_ylabel('Температура (°C)', color='white', fontsize=9)
        ax.grid(True, alpha=0.2, linestyle='--')
        ax.tick_params(colors='white', labelsize=8)
        
        # Средняя линия
        avg_temp = np.mean(history_data['temperature'])
        ax.axhline(y=avg_temp, color='yellow', linestyle=':', alpha=0.5, 
                  label=f'Средняя: {avg_temp:.1f}°C')
        ax.legend(fontsize=8, loc='upper right')
        
        plt.tight_layout()
        return self._fig_to_surface(fig)
    
    def create_ice_graph(self, history_data):
        """Создание графика ледового покрова"""
        if not history_data or len(history_data['time']) < 2:
            return None
        
        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        fig.patch.set_alpha(0.8)
        
        ax.plot(history_data['time'], history_data['ice'], 
                color=COLORS['graph_ice'], linewidth=2)
        ax.fill_between(history_data['time'], history_data['ice'], 
                       alpha=0.3, color=COLORS['graph_ice'])
        
        ax.set_ylabel('Ледяной покров (%)', color='white', fontsize=9)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.2, linestyle='--')
        ax.tick_params(colors='white', labelsize=8)
        
        # Критическая зона
        ax.axhspan(0, 50, alpha=0.1, color='red', label='Критическая зона')
        
        plt.tight_layout()
        return self._fig_to_surface(fig)
    
    def create_species_graph(self, history_data):
        """Создание графика популяций"""
        if not history_data or len(history_data['time']) < 2:
            return None
        
        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        fig.patch.set_alpha(0.8)
        
        # Нормализуем популяции для графика
        if 'bear_pop' in history_data and 'seal_pop' in history_data:
            bears_norm = np.array(history_data['bear_pop']) / max(history_data['bear_pop']) * 100
            seals_norm = np.array(history_data['seal_pop']) / max(history_data['seal_pop']) * 100
            
            ax.plot(history_data['time'], bears_norm, 
                    color=COLORS['bear'], linewidth=2, label='Медведи')
            ax.plot(history_data['time'], seals_norm,
                    color=COLORS['seal'], linewidth=2, label='Тюлени', alpha=0.8)
        
        ax.set_ylabel('Популяция (%)', color='white', fontsize=9)
        ax.grid(True, alpha=0.2, linestyle='--')
        ax.tick_params(colors='white', labelsize=8)
        ax.legend(fontsize=8, loc='upper right')
        
        plt.tight_layout()
        return self._fig_to_surface(fig)
    
    def _fig_to_surface(self, fig):
        """Конвертация фигуры matplotlib в Surface PyGame"""
        canvas = agg.FigureCanvasAgg(fig)
        canvas.draw()
        
        renderer = canvas.get_renderer()
        raw_data = renderer.tostring_rgb()
        size = canvas.get_width_height()
        
        surface = pygame.image.fromstring(raw_data, size, "RGB")
        plt.close(fig)
        
        return surface

class ArcticVisualization:
    """Визуализация арктической экосистемы"""
    
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.offset_x = 0
        self.offset_y = 0
        self.zoom = 1.0
        
    def render_scene(self, surface, model):
        """Отрисовка арктической сцены"""
        # Фон - небо
        for y in range(self.height):
            # Градиентное небо
            sky_color = (
                int(10 + y * 0.05),
                int(20 + y * 0.1),
                int(40 + y * 0.15)
            )
            pygame.draw.line(surface, sky_color, (0, y), (self.width, y))
        
        # Солнце/луна
        sun_x = self.width - 100
        sun_y = 100
        if model.temperature > -5:
            pygame.draw.circle(surface, (255, 255, 200), (sun_x, sun_y), 40)
        else:
            pygame.draw.circle(surface, (200, 220, 255), (sun_x, sun_y), 35)
            pygame.draw.circle(surface, (150, 180, 220), (sun_x-10, sun_y-10), 30)
        
        # Море
        sea_level = self.height * 0.6
        sea_rect = pygame.Rect(0, sea_level, self.width, self.height - sea_level)
        
        # Градиент моря
        for i in range(int(sea_rect.height / 10)):
            depth = i / (sea_rect.height / 10)
            color = (
                int(20 + depth * 30),
                int(50 + depth * 70),
                int(100 + depth * 100)
            )
            pygame.draw.rect(surface, color, 
                           (0, sea_level + i * 10, self.width, 10))
        
        # Лёд
        ice_thickness = (model.ice_coverage / 100) * 150
        ice_top = sea_level - ice_thickness
        
        # Ледяной покров с текстурой
        ice_rect = pygame.Rect(0, ice_top, self.width, ice_thickness)
        pygame.draw.rect(surface, COLORS['ice'], ice_rect)
        
        # Трещины во льду
        for i in range(20):
            crack_x = np.random.randint(0, self.width)
            crack_width = np.random.randint(1, 3)
            pygame.draw.line(surface, COLORS['ice_melting'], 
                           (crack_x, ice_top), 
                           (crack_x, sea_level), 
                           crack_width)
        
        # Айсберги
        for i in range(int(model.ice_coverage / 20)):
            iceberg_x = 100 + i * 150
            iceberg_width = 80 + np.sin(model.current_time + i) * 20
            iceberg_height = 120 + np.cos(model.current_time + i) * 30
            
            points = [
                (iceberg_x, sea_level),
                (iceberg_x + iceberg_width/2, sea_level - iceberg_height),
                (iceberg_x + iceberg_width, sea_level),
            ]
            pygame.draw.polygon(surface, (230, 240, 255), points)
        
        # Животные
        self._render_animals(surface, model)
        
        # Облака
        self._render_clouds(surface, model.current_time)
        
        # Информационные надписи
        self._render_overlays(surface, model)
    
    def _render_animals(self, surface, model):
        """Отрисовка животных"""
        # Киты
        whale_count = int(model.populations.get('beluga', 0) / 10)
        for i in range(min(whale_count, 5)):
            whale_x = 200 + i * 120 + np.sin(model.current_time * 0.5 + i) * 50
            whale_y = self.height * 0.7 + np.cos(model.current_time * 0.3 + i) * 20
            
            # Тело кита
            pygame.draw.ellipse(surface, COLORS['whale'], 
                              (whale_x, whale_y, 100, 40))
            
            # Хвост
            tail_points = [
                (whale_x + 100, whale_y + 20),
                (whale_x + 130, whale_y),
                (whale_x + 130, whale_y + 40),
            ]
            pygame.draw.polygon(surface, COLORS['whale'], tail_points)
            
            # Фонтан
            if np.random.random() < 0.01:
                pygame.draw.line(surface, (200, 230, 255),
                               (whale_x + 20, whale_y),
                               (whale_x + 20, whale_y - 30), 3)
        
        # Тюлени на льду
        seal_count = int(model.populations.get('seal', 0) / 15)
        ice_top = self.height * 0.6 - (model.ice_coverage / 100) * 150
        
        for i in range(min(seal_count, 10)):
            seal_x = 50 + i * 70 + np.cos(model.current_time * 0.2 + i) * 30
            seal_y = ice_top - 20
            
            if seal_y < self.height * 0.6:  # На льду
                # Тело тюленя
                pygame.draw.ellipse(surface, COLORS['seal'], 
                                  (seal_x, seal_y, 60, 30))
                
                # Голова
                pygame.draw.circle(surface, COLORS['seal'], 
                                 (seal_x + 10, seal_y + 15), 15)
        
        # Медведи
        bear_count = int(model.populations.get('polar_bear', 0))
        for i in range(min(bear_count, 3)):
            bear_x = 300 + i * 150
            bear_y = ice_top - 50
            
            # Тело медведя
            pygame.draw.circle(surface, COLORS['bear'], 
                             (bear_x, bear_y), 25)
            pygame.draw.circle(surface, COLORS['bear'], 
                             (bear_x, bear_y - 30), 20)
            
            # Уши
            pygame.draw.circle(surface, (100, 100, 120), 
                             (bear_x - 15, bear_y - 40), 8)
            pygame.draw.circle(surface, (100, 100, 120), 
                             (bear_x + 15, bear_y - 40), 8)
        
        # Птицы
        bird_count = int(model.populations.get('seabird', 0) / 50)
        for i in range(min(bird_count, 15)):
            bird_x = (i * 40 + model.current_time * 20) % self.width
            bird_y = 100 + np.sin(model.current_time + i) * 30
            
            # Крылья
            wing_y_offset = np.sin(model.current_time * 5 + i) * 10
            pygame.draw.line(surface, COLORS['bird'],
                           (bird_x, bird_y),
                           (bird_x - 20, bird_y + 10 + wing_y_offset), 3)
            pygame.draw.line(surface, COLORS['bird'],
                           (bird_x, bird_y),
                           (bird_x + 20, bird_y + 10 - wing_y_offset), 3)
    
    def _render_clouds(self, surface, time):
        """Отрисовка облаков"""
        for i in range(5):
            cloud_x = (i * 200 + time * 10) % (self.width + 400) - 200
            cloud_y = 80 + i * 30
            
            # Группа кругов для облака
            for j in range(5):
                offset_x = np.sin(time + i + j) * 20
                offset_y = np.cos(time * 0.5 + i + j) * 10
                radius = 25 + np.sin(time + i + j) * 5
                
                alpha = 150 + int(np.sin(time + i) * 50)
                cloud_color = (alpha, alpha, alpha + 50)
                
                # Создаем поверхность с альфа-каналом
                cloud_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                pygame.draw.circle(cloud_surf, (*cloud_color, alpha), 
                                 (radius, radius), radius)
                
                surface.blit(cloud_surf, 
                           (cloud_x + offset_x - radius, 
                            cloud_y + offset_y - radius))
    
    def _render_overlays(self, surface, model):
        """Отрисовка информационных оверлеев"""
        font = pygame.font.Font(None, 24)
        
        # Температура
        temp_text = font.render(f"🌡️ {model.temperature:.1f}°C", True, COLORS['text'])
        surface.blit(temp_text, (20, 20))
        
        # Лёд
        ice_text = font.render(f"🧊 {model.ice_coverage:.0f}%", True, COLORS['text'])
        surface.blit(ice_text, (20, 50))
        
        # Загрязнение
        pollution_text = font.render(f"🏭 {model.pollution:.0f}%", True, 
                                   COLORS['text_danger'] if model.pollution > 50 else COLORS['text'])
        surface.blit(pollution_text, (20, 80))
        
        # День
        day_text = font.render(f"📅 День {int(model.current_time)}", True, COLORS['text'])
        surface.blit(day_text, (20, 110))
        
        # Стабильность
        stability_color = (
            COLORS['text_success'] if model.stats['stability_score'] > 70 else
            COLORS['text_warning'] if model.stats['stability_score'] > 40 else
            COLORS['text_danger']
        )
        stability_text = font.render(f"⚖️ {model.stats['stability_score']:.0f}/100", 
                                   True, stability_color)
        surface.blit(stability_text, (20, 140))

class UIComponent:
    """Компонент пользовательского интерфейса"""
    
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.children = []
        self.visible = True
        self.enabled = True
    
    def add_child(self, child):
        self.children.append(child)
    
    def draw(self, surface):
        if not self.visible:
            return
        
        # Рисуем себя
        self._draw_self(surface)
        
        # Рисуем детей
        for child in self.children:
            child.draw(surface)
    
    def _draw_self(self, surface):
        """Виртуальный метод для переопределения"""
        pass
    
    def handle_event(self, event):
        if not self.enabled or not self.visible:
            return False
        
        # Обрабатываем детей
        for child in reversed(self.children):  # Сначала верхние элементы
            if child.handle_event(event):
                return True
        
        # Обрабатываем себя
        return self._handle_self(event)
    
    def _handle_self(self, event):
        """Виртуальный метод для переопределения"""
        return False
    
    def update(self, dt):
        """Обновление состояния"""
        for child in self.children:
            child.update(dt)

class Button(UIComponent):
    """Кнопка интерфейса"""
    
    def __init__(self, x, y, width, height, text, action=None):
        super().__init__(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False
        self.clicked = False
        self.color_normal = COLORS['panel']
        self.color_hover = COLORS['panel_light']
        self.color_click = COLORS['border']
    
    def _draw_self(self, surface):
        # Выбор цвета
        if self.clicked:
            color = self.color_click
        elif self.hovered:
            color = self.color_hover
        else:
            color = self.color_normal
        
        # Фон
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['border'], self.rect, 2, border_radius=8)
        
        # Текст
        font = pygame.font.Font(None, 24)
        text_surf = font.render(self.text, True, COLORS['text'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def _handle_self(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            return self.hovered
            
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.clicked = True
                return True
                
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.clicked and self.rect.collidepoint(event.pos):
                self.clicked = False
                if self.action:
                    self.action()
                return True
            self.clicked = False
        
        return False

class Slider(UIComponent):
    """Слайдер для управления параметрами"""
    
    def __init__(self, x, y, width, label, min_val, max_val, initial_val, on_change=None):
        super().__init__(x, y, width, 60)
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.on_change = on_change
        self.dragging = False
        self.knob_radius = 12
        
    def _draw_self(self, surface):
        # Метка
        font = pygame.font.Font(None, 22)
        label_surf = font.render(self.label, True, COLORS['text'])
        surface.blit(label_surf, (self.rect.x, self.rect.y - 25))
        
        # Значение
        value_surf = font.render(f"{self.value:.1f}", True, COLORS['text_secondary'])
        surface.blit(value_surf, (self.rect.right - 50, self.rect.y - 25))
        
        # Дорожка слайдера
        track_y = self.rect.y + 30
        pygame.draw.rect(surface, COLORS['panel_light'], 
                        (self.rect.x, track_y - 3, self.rect.width, 6), 
                        border_radius=3)
        
        # Заполненная часть
        fill_width = ((self.value - self.min_val) / 
                     (self.max_val - self.min_val)) * self.rect.width
        pygame.draw.rect(surface, COLORS['border'], 
                        (self.rect.x, track_y - 3, fill_width, 6), 
                        border_radius=3)
        
        # Ползунок
        knob_x = self.rect.x + fill_width
        pygame.draw.circle(surface, COLORS['text'], 
                          (int(knob_x), track_y), self.knob_radius)
        pygame.draw.circle(surface, COLORS['border'], 
                          (int(knob_x), track_y), self.knob_radius, 2)
    
    def _handle_self(self, event):
        track_y = self.rect.y + 30
        knob_rect = pygame.Rect(
            self.rect.x + ((self.value - self.min_val) / 
                          (self.max_val - self.min_val)) * self.rect.width - self.knob_radius,
            track_y - self.knob_radius,
            self.knob_radius * 2,
            self.knob_radius * 2
        )
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if knob_rect.collidepoint(event.pos):
                self.dragging = True
                return True
            elif self.rect.collidepoint((event.pos[0], track_y)):
                # Клик по дорожке
                rel_x = event.pos[0] - self.rect.x
                self.value = self.min_val + (rel_x / self.rect.width) * (self.max_val - self.min_val)
                self.value = max(self.min_val, min(self.max_val, self.value))
                if self.on_change:
                    self.on_change(self.value)
                return True
                
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                return True
                
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            rel_x = event.pos[0] - self.rect.x
            self.value = self.min_val + (rel_x / self.rect.width) * (self.max_val - self.min_val)
            self.value = max(self.min_val, min(self.max_val, self.value))
            if self.on_change:
                self.on_change(self.value)
            return True
        
        return False

class DigitalTwinSimulator:
    """Главный класс симулятора цифрового двойника"""
    
    def __init__(self):
        # Окно PyGame
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("ЦИФРОВОЙ ДВОЙНИК АРКТИЧЕСКОЙ ЭКОСИСТЕМЫ")
        
        # Модели
        self.model = ScientificModel()
        self.ai = AIAnalyst()
        self.graph_renderer = GraphRenderer()
        self.visualization = ArcticVisualization(800, 600)
        
        # Интерфейс
        self.ui_components = []
        self._setup_ui()
        
        # Состояние
        self.paused = False
        self.speed_multiplier = 1.0
        self.last_update_time = pygame.time.get_ticks()
        self.current_time = 0
        
        # Графики
        self.graph_surfaces = {}
        self.last_graph_update = 0
        
        # Загрузка шрифтов
        try:
            self.title_font = pygame.font.Font(None, 36)
            self.normal_font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 18)
        except:
            self.title_font = pygame.font.SysFont('arial', 36)
            self.normal_font = pygame.font.SysFont('arial', 24)
            self.small_font = pygame.font.SysFont('arial', 18)
    
    def _setup_ui(self):
        """Настройка пользовательского интерфейса"""
        
        # Панель управления слева
        control_panel = UIComponent(10, 10, 350, HEIGHT - 20)
        
        # Кнопки управления симуляцией
        control_panel.add_child(Button(20, 20, 150, 40, "⏸️ Пауза", 
                                      lambda: self.toggle_pause()))
        control_panel.add_child(Button(180, 20, 150, 40, "🔄 Сброс", 
                                      lambda: self.reset_simulation()))
        control_panel.add_child(Button(20, 70, 150, 40, "💾 Сохранить", 
                                      lambda: self.save_simulation()))
        control_panel.add_child(Button(180, 70, 150, 40, "📂 Загрузить", 
                                      lambda: self.load_simulation()))
        
        # Слайдеры управления
        control_panel.add_child(Slider(20, 130, 310, "Скорость симуляции", 
                                      0.1, 5.0, 1.0, 
                                      lambda v: setattr(self, 'speed_multiplier', v)))
        control_panel.add_child(Slider(20, 200, 310, "Температура", 
                                      -30.0, 10.0, self.model.temperature,
                                      lambda v: setattr(self.model, 'temperature', v)))
        control_panel.add_child(Slider(20, 270, 310, "Загрязнение", 
                                      0.0, 100.0, self.model.pollution,
                                      lambda v: setattr(self.model, 'pollution', v)))
        
        # Кнопки вмешательств
        interventions = [
            ("🧹 Очистка", "reduce_pollution", 20, 340),
            ("❄️ Охлаждение", "cooling", 180, 340),
            ("🔥 Нагрев", "heating", 20, 390),
            ("🐟 Рыболовство", "add_fish", 180, 390),
            ("🐻 Защита медведей", "protect_bears", 20, 440),
            ("🌊 Очистка океана", "cleanup", 180, 440)
        ]
        
        for text, action, x, y in interventions:
            control_panel.add_child(Button(x, y, 150, 40, text,
                                          lambda a=action: self.model.apply_intervention(a)))
        
        # Панель ИИ справа
        ai_panel = UIComponent(WIDTH - 360, 10, 350, HEIGHT - 20)
        
        self.ui_components.append(control_panel)
        self.ui_components.append(ai_panel)
    
    def toggle_pause(self):
        """Переключение паузы"""
        self.paused = not self.paused
    
    def reset_simulation(self):
        """Сброс симуляции"""
        self.model.reset()
        self.ai = AIAnalyst()
        self.paused = False
    
    def save_simulation(self):
        """Сохранение симуляции"""
        self.model.save_to_file("arctic_save.json")
        print("Симуляция сохранена в arctic_save.json")
    
    def load_simulation(self):
        """Загрузка симуляции"""
        if self.model.load_from_file("arctic_save.json"):
            print("Симуляция загружена из arctic_save.json")
    
    def _update_graphs(self):
        """Обновление графиков"""
        current_time = pygame.time.get_ticks()
        if current_time - self.last_graph_update > 1000:  # Обновлять раз в секунду
            history = self.model.get_recent_history(100)
            if history:
                self.graph_surfaces['temperature'] = self.graph_renderer.create_temperature_graph(history)
                self.graph_surfaces['ice'] = self.graph_renderer.create_ice_graph(history)
                self.graph_surfaces['species'] = self.graph_renderer.create_species_graph(history)
            self.last_graph_update = current_time
    
    def _draw_ui(self):
        """Отрисовка пользовательского интерфейса"""
        
        # Панель ИИ-аналитика
        ai_text = self.ai.get_display_text()
        ai_y = 50
        
        # Заголовок ИИ
        ai_title = self.title_font.render("🤖 ИИ-АНАЛИТИК", True, COLORS['text_success'])
        self.screen.blit(ai_title, (WIDTH - 350, 20))
        
        # Текст анализа
        font = self.normal_font
        for line in ai_text:
            color = COLORS['text_danger'] if 'ПРЕДУПРЕЖДЕНИЯ' in line else \
                   COLORS['text_warning'] if 'ПРОГНОЗЫ' in line else \
                   COLORS['text_success'] if 'РЕКОМЕНДАЦИИ' in line else \
                   COLORS['text_secondary'] if 'ИНСАЙТЫ' in line else \
                   COLORS['text']
            
            text_surf = font.render(line, True, color)
            self.screen.blit(text_surf, (WIDTH - 340, ai_y))
            ai_y += 30
        
        # Графики
        graph_y = 400
        if 'temperature' in self.graph_surfaces:
            self.screen.blit(self.graph_surfaces['temperature'], (WIDTH - 350, graph_y))
            graph_y += 110
        
        if 'ice' in self.graph_surfaces:
            self.screen.blit(self.graph_surfaces['ice'], (WIDTH - 350, graph_y))
            graph_y += 110
        
        if 'species' in self.graph_surfaces:
            self.screen.blit(self.graph_surfaces['species'], (WIDTH - 350, graph_y))
        
        # Статистика
        stats_y = HEIGHT - 150
        stats = [
            f"📊 Биоразнообразие: {self.model.stats['biodiversity_index']:.2f}",
            f"⚖️ Биомасса: {self.model.stats['total_biomass']:.0f} т",
            f"📅 Прошло дней: {int(self.model.current_time)}",
            f"⚡ Скорость: {self.speed_multiplier:.1f}x"
        ]
        
        for stat in stats:
            text_surf = self.small_font.render(stat, True, COLORS['text_secondary'])
            self.screen.blit(text_surf, (WIDTH - 340, stats_y))
            stats_y += 25
        
        # Индикатор паузы
        if self.paused:
            pause_surf = self.title_font.render("ПАУЗА", True, COLORS['text_warning'])
            pause_rect = pause_surf.get_rect(center=(WIDTH // 2, 30))
            self.screen.blit(pause_surf, pause_rect)
    
    def run(self):
        """Главный цикл симуляции"""
        clock = pygame.time.Clock()
        running = True
        
        print("=" * 60)
        print("ЦИФРОВОЙ ДВОЙНИК АРКТИЧЕСКОЙ ЭКОСИСТЕМЫ")
        print("=" * 60)
        print("\n🎯 ЦЕЛЬ: Управляйте параметрами для поддержания баланса экосистемы")
        print("\n УПРАВЛЕНИЕ:")
        print("• ЛКМ - взаимодействие с интерфейсом")
        print("• ПРОБЕЛ - пауза/продолжить")
        print("• R - сброс симуляции")
        print("• S - сохранить")
        print("• L - загрузить")
        print("• ESC - выход")
        print("\n ИИ-АНАЛИТИК: Следите за рекомендациями и прогнозами")
        print("=" * 60)
        
        while running:
            current_time = pygame.time.get_ticks()
            dt = (current_time - self.last_update_time) / 1000.0  # В секундах
            self.last_update_time = current_time
            self.current_time = current_time / 1000.0
            
            # Обработка событий
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        self.toggle_pause()
                    elif event.key == pygame.K_r:
                        self.reset_simulation()
                    elif event.key == pygame.K_s:
                        self.save_simulation()
                    elif event.key == pygame.K_l:
                        self.load_simulation()
                
                # Передача событий UI
                for ui in self.ui_components:
                    ui.handle_event(event)
            
            # Обновление модели
            if not self.paused:
                model_dt = dt * self.speed_multiplier * 0.1  # Масштабирование времени
                self.model.update(model_dt)
                
                # Анализ ИИ
                self.ai.analyze(self.model, self.current_time)
                
                # Обновление графиков
                self._update_graphs()
            
            # Отрисовка
            self.screen.fill(COLORS['background'])
            
            # Визуализация экосистемы
            viz_surface = pygame.Surface((800, 600))
            self.visualization.render_scene(viz_surface, self.model)
            self.screen.blit(viz_surface, (370, 150))
            
            # Отрисовка UI компонентов
            for ui in self.ui_components:
                ui.draw(self.screen)
            
            # Отрисовка дополнительного UI
            self._draw_ui()
            
            # Заголовок
            title = self.title_font.render("ЦИФРОВОЙ ДВОЙНИК АРКТИКИ", True, COLORS['text'])
            subtitle = self.small_font.render("Научная симуляция экосистемы с ИИ-аналитиком", 
                                            True, COLORS['text_secondary'])
            
            title_rect = title.get_rect(center=(WIDTH // 2, 40))
            subtitle_rect = subtitle.get_rect(center=(WIDTH // 2, 75))
            
            self.screen.blit(title, title_rect)
            self.screen.blit(subtitle, subtitle_rect)
            
            # FPS
            fps = int(clock.get_fps())
            fps_text = self.small_font.render(f"FPS: {fps}", True, COLORS['text_secondary'])
            self.screen.blit(fps_text, (10, HEIGHT - 30))
            
            pygame.display.flip()
            clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    # Создание необходимых директорий
    import os
    os.makedirs("assets/fonts", exist_ok=True)
    
    # Запуск симулятора
    simulator = DigitalTwinSimulator()
    simulator.run()