import json
import os
from typing import Dict, List, Tuple

class RatingSystem:
    """Система рейтинга для блэкджека"""
    
    def __init__(self, rating_file: str = "user_ratings.json"):
        self.rating_file = rating_file
        self.ratings = self._load_ratings()
    
    def _load_ratings(self) -> Dict[int, Dict]:
        """Загружает рейтинги из файла"""
        if os.path.exists(self.rating_file):
            try:
                with open(self.rating_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}
    
    def _save_ratings(self):
        """Сохраняет рейтинги в файл"""
        with open(self.rating_file, 'w', encoding='utf-8') as f:
            json.dump(self.ratings, f, ensure_ascii=False, indent=2)
    
    def update_rating(self, user_id: int, username: str, result: str):
        """Обновляет рейтинг пользователя на основе результата игры
        
        Args:
            user_id: ID пользователя
            username: Имя пользователя
            result: Результат игры ('win', 'lose', 'tie')
        """
        if user_id not in self.ratings:
            self.ratings[user_id] = {
                'username': username,
                'rating': 0,
                'games_played': 0,
                'wins': 0,
                'losses': 0,
                'ties': 0
            }
        
        user_data = self.ratings[user_id]
        user_data['username'] = username  # Обновляем username на случай изменения
        user_data['games_played'] += 1
        
        if result == 'win':
            user_data['rating'] += 1  # +🏆 за победу
            user_data['wins'] += 1
        elif result == 'lose':
            user_data['rating'] -= 1  # -🏆 за поражение
            user_data['losses'] += 1
        elif result == 'tie':
            # При ничьей рейтинг не изменяется
            user_data['ties'] += 1
        
        # Рейтинг не может быть отрицательным
        user_data['rating'] = max(0, user_data['rating'])
        
        self._save_ratings()
    
    def get_user_rating(self, user_id: int) -> Dict:
        """Получает рейтинг конкретного пользователя"""
        return self.ratings.get(user_id, {
            'username': 'Unknown',
            'rating': 0,
            'games_played': 0,
            'wins': 0,
            'losses': 0,
            'ties': 0
        })
    
    def get_top_ratings(self, limit: int = 10) -> List[Tuple[int, Dict]]:
        """Получает топ рейтингов пользователей"""
        sorted_users = sorted(
            self.ratings.items(),
            key=lambda x: (x[1]['rating'], x[1]['wins']),
            reverse=True
        )
        return sorted_users[:limit]
    
    def format_rating_message(self, user_id: int) -> str:
        """Форматирует сообщение с рейтингом пользователя"""
        user_data = self.get_user_rating(user_id)
        username = user_data['username']
        
        # Создаем копируемый username
        copyable_username = f"@{username}" if username != 'Unknown' else "Unknown"
        
        message = f"🏆 <b>Ваш рейтинг</b>\n\n"
        message += f"👤 Игрок: {copyable_username}\n"
        message += f"⭐ Рейтинг: {user_data['rating']} 🏆\n"
        message += f"🎮 Игр сыграно: {user_data['games_played']}\n"
        message += f"✅ Побед: {user_data['wins']}\n"
        message += f"❌ Поражений: {user_data['losses']}\n"
        message += f"🤝 Ничьих: {user_data['ties']}\n"
        
        if user_data['games_played'] > 0:
            win_rate = (user_data['wins'] / user_data['games_played']) * 100
            message += f"📊 Процент побед: {win_rate:.1f}%"
        
        return message
    
    def format_leaderboard(self, limit: int = 10) -> str:
        """Форматирует таблицу лидеров"""
        top_users = self.get_top_ratings(limit)
        
        if not top_users:
            return "🏆 <b>Таблица лидеров</b>\n\nПока никто не играл!"
        
        message = "🏆 <b>Таблица лидеров</b>\n\n"
        
        for i, (user_id, user_data) in enumerate(top_users, 1):
            username = user_data['username']
            copyable_username = f"@{username}" if username != 'Unknown' else "Unknown"
            
            # Эмодзи для позиций
            if i == 1:
                medal = "🥇"
            elif i == 2:
                medal = "🥈"
            elif i == 3:
                medal = "🥉"
            else:
                medal = f"{i}."
            
            message += f"{medal} {copyable_username} - {user_data['rating']} 🏆\n"
        
        return message
