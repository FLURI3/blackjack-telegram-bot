import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from game_logic import BlackjackGame
from rating_system import RatingSystem

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Инициализация системы рейтинга
rating_system = RatingSystem()

# Состояния для FSM
class GameStates(StatesGroup):
    waiting_for_bet = State()
    playing = State()

# Словарь для хранения игр пользователей
user_games = {}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start - показывает главное меню"""
    username = message.from_user.username or message.from_user.first_name or "Игрок"
    
    # Создаем главное меню
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Играть", callback_data="play_game")],
        [InlineKeyboardButton(text="🏆 Мой рейтинг", callback_data="my_rating")],
        [InlineKeyboardButton(text="📊 Таблица лидеров", callback_data="leaderboard")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
        [InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help_menu")]
    ])
    
    welcome_text = (
        f"🎰 <b>Добро пожаловать в игру Блэкджек, {username}!</b>\n\n"
        "Выберите действие из меню ниже:"
    )
    
    await message.answer(welcome_text, reply_markup=keyboard, parse_mode="HTML")

async def animate_card_dealing(message: types.Message, game: BlackjackGame, is_initial: bool = True):
    """Анимация раздачи карт с редактированием сообщения"""
    if is_initial:
        # Начинаем с пустого состояния
        text = "🎯 Раздаем карты...\n\n"
        text += "🎯 Ваши карты: \n"
        text += "📊 Ваши очки: 0\n\n"
        text += "🤖 Карты дилера: \n"
        text += "📊 Очки дилера: 0"
        
        msg = await message.answer(text)
        await asyncio.sleep(1)
        
        # Первая карта игрока
        player_cards = game.get_player_cards()
        text = f"🎯 Ваши карты: {player_cards[0]}\n"
        text += f"📊 Ваши очки: {game._calculate_score([game.player_cards[0]])}\n\n"
        text += "🤖 Карты дилера: \n"
        text += "📊 Очки дилера: 0"
        
        await msg.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Первая карта дилера
        dealer_cards = game.get_dealer_cards()
        text = f"🎯 Ваши карты: {player_cards[0]}\n"
        text += f"📊 Ваши очки: {game._calculate_score([game.player_cards[0]])}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]}\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await msg.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Вторая карта игрока
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]}\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await msg.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Вторая карта дилера (скрыта)
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]} ❓\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await msg.edit_text(text)
        await asyncio.sleep(0.8)
        
        return msg
    else:
        # Анимация дополнительной карты
        return await message.answer("🃏 Выдаем карту...")

async def animate_card_dealing_edit(message: types.Message, game: BlackjackGame, is_initial: bool = True):
    """Анимация раздачи карт с редактированием существующего сообщения"""
    if is_initial:
        # Начинаем с пустого состояния
        text = "🎯 Раздаем карты...\n\n"
        text += "🎯 Ваши карты: \n"
        text += "📊 Ваши очки: 0\n\n"
        text += "🤖 Карты дилера: \n"
        text += "📊 Очки дилера: 0"
        
        await message.edit_text(text)
        await asyncio.sleep(1)
        
        # Первая карта игрока
        player_cards = game.get_player_cards()
        text = f"🎯 Ваши карты: {player_cards[0]}\n"
        text += f"📊 Ваши очки: {game._calculate_score([game.player_cards[0]])}\n\n"
        text += "🤖 Карты дилера: \n"
        text += "📊 Очки дилера: 0"
        
        await message.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Первая карта дилера
        dealer_cards = game.get_dealer_cards()
        text = f"🎯 Ваши карты: {player_cards[0]}\n"
        text += f"📊 Ваши очки: {game._calculate_score([game.player_cards[0]])}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]}\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await message.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Вторая карта игрока
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]}\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await message.edit_text(text)
        await asyncio.sleep(0.8)
        
        # Вторая карта дилера (скрыта)
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
        text += f"🤖 Карты дилера: {dealer_cards[0]} ❓\n"
        text += f"📊 Очки дилера: {game._calculate_score([game.dealer_cards[0]])}"
        
        await message.edit_text(text)
        await asyncio.sleep(0.8)
        
        return message
    else:
        # Анимация дополнительной карты
        return await message.answer("🃏 Выдаем карту...")

async def start_game(message: types.Message, state: FSMContext):
    """Обработчик команды /play - начало новой игры"""
    user_id = message.from_user.id
    
    # Создаем новую игру для пользователя
    user_games[user_id] = BlackjackGame()
    game = user_games[user_id]
    
    # Раздаем начальные карты
    game.deal_initial_cards()
    
    await state.set_state(GameStates.playing)
    
    # Анимация раздачи карт с редактированием сообщения
    msg = await animate_card_dealing(message, game, is_initial=True)
    
    # Проверяем на блэкджек сразу после раздачи
    if game.is_blackjack() and game.is_dealer_blackjack():
        # Оба игрока имеют блэкджек - ничья
        player_cards = game.get_player_cards()
        dealer_cards = game.get_dealer_cards()
        
        # Обновляем рейтинг
        username = message.from_user.username or message.from_user.first_name or "Unknown"
        rating_system.update_rating(user_id, username, "tie")
        
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
        text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
        text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
        text += "🤝 Ничья! Оба игрока имеют блэкджек!"
        
        # Создаем кнопки для повторной игры
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
            [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
        ])
        
        await msg.edit_text(text, reply_markup=keyboard)
        return
    
    elif game.is_blackjack():
        # У игрока блэкджек
        player_cards = game.get_player_cards()
        
        # Обновляем рейтинг
        username = message.from_user.username or message.from_user.first_name or "Unknown"
        rating_system.update_rating(user_id, username, "win")
        
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
        text += "🎉 Поздравляем! У вас блэкджек! Вы выиграли!"
        
        # Создаем кнопки для повторной игры
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
            [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
        ])
        
        await msg.edit_text(text, reply_markup=keyboard)
        return
    
    elif game.is_dealer_blackjack():
        # У дилера блэкджек
        dealer_cards = game.get_dealer_cards()
        
        # Обновляем рейтинг
        username = message.from_user.username or message.from_user.first_name or "Unknown"
        rating_system.update_rating(user_id, username, "lose")
        
        text = f"🎯 Ваши карты: {' '.join(game.get_player_cards())}\n"
        text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
        text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
        text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
        text += "😞 У дилера блэкджек! Вы проиграли!"
        
        # Создаем кнопки для повторной игры
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
            [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
        ])
        
        await msg.edit_text(text, reply_markup=keyboard)
        return
    
    # Показываем карты и предлагаем действия
    await show_game_state_edit(msg, game)

async def show_game_state_edit(msg: types.Message, game: BlackjackGame):
    """Показать текущее состояние игры с редактированием сообщения"""
    player_cards = game.get_player_cards()
    dealer_cards = game.get_dealer_cards()
    player_score = game.get_player_score()
    
    # Формируем сообщение с картами
    player_cards_text = " ".join([card for card in player_cards])
    
    # Показываем только первую карту дилера, вторую скрываем
    if len(dealer_cards) >= 2:
        dealer_cards_text = f"{dealer_cards[0]} ❓"
        dealer_score = game._calculate_score([game.dealer_cards[0]])
    else:
        dealer_cards_text = " ".join([card for card in dealer_cards])
        dealer_score = game.get_dealer_score()
    
    text = f"🎯 Ваши карты: {player_cards_text}\n"
    text += f"📊 Ваши очки: {player_score}\n\n"
    text += f"🤖 Карты дилера: {dealer_cards_text}\n"
    text += f"📊 Очки дилера: {dealer_score}\n\n"
    
    # Проверяем состояние игры
    if game.is_player_busted():
        text += "💥 Перебор! Вы проиграли!"
        await msg.edit_text(text)
        return
    
    if game.is_dealer_busted():
        text += "🎉 Дилер перебрал! Вы выиграли!"
        await msg.edit_text(text)
        return
    
    if game.is_blackjack():
        text += "🎉 Блэкджек! Вы выиграли!"
        await msg.edit_text(text)
        return
    
    # Создаем кнопки для действий
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Взять карту", callback_data="hit")],
        [InlineKeyboardButton(text="✋ Остановиться", callback_data="stand")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
    ])
    
    await msg.edit_text(text, reply_markup=keyboard)

async def show_game_state(message: types.Message, game: BlackjackGame):
    """Показать текущее состояние игры"""
    player_cards = game.get_player_cards()
    dealer_cards = game.get_dealer_cards()
    player_score = game.get_player_score()
    
    # Формируем сообщение с картами
    player_cards_text = " ".join([card for card in player_cards])
    
    # Показываем только первую карту дилера, вторую скрываем
    if len(dealer_cards) >= 2:
        dealer_cards_text = f"{dealer_cards[0]} ❓"
        dealer_score = game._calculate_score([game.dealer_cards[0]])
    else:
        dealer_cards_text = " ".join([card for card in dealer_cards])
        dealer_score = game.get_dealer_score()
    
    text = f"🎯 Ваши карты: {player_cards_text}\n"
    text += f"📊 Ваши очки: {player_score}\n\n"
    text += f"🤖 Карты дилера: {dealer_cards_text}\n"
    text += f"📊 Очки дилера: {dealer_score}\n\n"
    
    # Проверяем состояние игры
    if game.is_player_busted():
        text += "💥 Перебор! Вы проиграли!"
        await message.answer(text)
        return
    
    if game.is_dealer_busted():
        text += "🎉 Дилер перебрал! Вы выиграли!"
        await message.answer(text)
        return
    
    if game.is_blackjack():
        text += "🎉 Блэкджек! Вы выиграли!"
        await message.answer(text)
        return
    
    # Создаем кнопки для действий
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Взять карту", callback_data="hit")],
        [InlineKeyboardButton(text="✋ Остановиться", callback_data="stand")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
    ])
    
    await message.answer(text, reply_markup=keyboard)

@dp.callback_query(lambda c: c.data in ["hit", "stand", "play_again", "menu", "play_game", "my_rating", "leaderboard", "settings", "help_menu"])
async def process_game_action(callback_query: types.CallbackQuery, state: FSMContext):
    """Обработчик действий в игре"""
    user_id = callback_query.from_user.id
    
    # Обработка кнопок меню (не требуют игры)
    if callback_query.data == "play_game":
        # Начинаем новую игру через callback
        user_id = callback_query.from_user.id
        
        # Создаем новую игру для пользователя
        user_games[user_id] = BlackjackGame()
        game = user_games[user_id]
        
        # Раздаем начальные карты
        game.deal_initial_cards()
        
        await state.set_state(GameStates.playing)
        
        # Анимация раздачи карт с редактированием сообщения
        msg = await animate_card_dealing_edit(callback_query.message, game, is_initial=True)
        
        # Проверяем на блэкджек сразу после раздачи
        if game.is_blackjack() and game.is_dealer_blackjack():
            # Оба игрока имеют блэкджек - ничья
            player_cards = game.get_player_cards()
            dealer_cards = game.get_dealer_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "tie")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
            text += "🤝 Ничья! Оба игрока имеют блэкджек!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        elif game.is_blackjack():
            # У игрока блэкджек
            player_cards = game.get_player_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "win")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
            text += "🎉 Поздравляем! У вас блэкджек! Вы выиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        elif game.is_dealer_blackjack():
            # У дилера блэкджек
            dealer_cards = game.get_dealer_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "lose")
            
            text = f"🎯 Ваши карты: {' '.join(game.get_player_cards())}\n"
            text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
            text += "😞 У дилера блэкджек! Вы проиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        # Показываем карты и предлагаем действия
        await show_game_state_edit(msg, game)
        await callback_query.answer()
        return
    
    elif callback_query.data == "my_rating":
        # Показываем рейтинг пользователя
        username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
        rating_message = rating_system.format_rating_message(user_id)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
        ])
        
        await callback_query.message.edit_text(rating_message, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
        return
    
    elif callback_query.data == "leaderboard":
        # Показываем таблицу лидеров
        leaderboard_message = rating_system.format_leaderboard()
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
        ])
        
        await callback_query.message.edit_text(leaderboard_message, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
        return
    
    elif callback_query.data == "settings":
        # Показываем настройки
        settings_text = (
            "⚙️ <b>Настройки</b>\n\n"
            "🔧 Доступные настройки:\n"
            "• Язык: Русский\n"
            "• Уведомления: Включены\n"
            "• Звуки: Включены\n\n"
            "Настройки будут добавлены в следующих обновлениях!"
        )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
        ])
        
        await callback_query.message.edit_text(settings_text, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
        return
    
    elif callback_query.data == "help_menu":
        # Показываем помощь
        help_text = (
            "ℹ️ <b>Помощь</b>\n\n"
            "🎮 <b>Как играть:</b>\n"
            "• Цель - набрать 21 очко или максимально близко к этому числу\n"
            "• Туз = 1 или 11 очков\n"
            "• Картинки (J, Q, K) = 10 очков\n"
            "• Числовые карты = их номинал\n"
            "• Если сумма больше 21 - вы проиграли\n\n"
            "🏆 <b>Система рейтинга:</b>\n"
            "• Победа: +1 🏆\n"
            "• Поражение: -1 🏆\n"
            "• Ничья: рейтинг не изменяется\n\n"
            "📊 <b>Команды:</b>\n"
            "/start - Главное меню\n"
            "/help - Эта справка"
        )
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="menu")]
        ])
        
        await callback_query.message.edit_text(help_text, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
        return
    
    elif callback_query.data == "menu":
        # Возвращаемся в главное меню
        username = callback_query.from_user.username or callback_query.from_user.first_name or "Игрок"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Играть", callback_data="play_game")],
            [InlineKeyboardButton(text="🏆 Мой рейтинг", callback_data="my_rating")],
            [InlineKeyboardButton(text="📊 Таблица лидеров", callback_data="leaderboard")],
            [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
            [InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help_menu")]
        ])
        
        welcome_text = (
            f"🎰 <b>Добро пожаловать в игру Блэкджек, {username}!</b>\n\n"
            "Выберите действие из меню ниже:"
        )
        
        await callback_query.message.edit_text(welcome_text, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
        return
    
    # Проверяем, нужна ли игра для игровых действий
    if callback_query.data in ["hit", "stand", "play_again"]:
        if user_id not in user_games:
            await callback_query.answer("Игра не найдена. Используйте /play для начала новой игры.")
            return
        game = user_games[user_id]
    
    if callback_query.data == "hit":
        # Анимация взятия карты
        temp_msg = await callback_query.message.answer("🃏 Выдаем карту...")
        await asyncio.sleep(1)
        
        # Игрок берет карту
        game.player_hit()
        
        # Удаляем временное сообщение
        await temp_msg.delete()
        
        if game.is_player_busted():
            # Игрок перебрал
            player_cards = game.get_player_cards()
            dealer_cards = game.get_dealer_cards()
            player_score = game.get_player_score()
            dealer_score = game.get_dealer_score()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "lose")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: {player_score}\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: {dealer_score}\n\n"
            text += "💥 Перебор! Вы проиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await callback_query.message.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        if game.get_player_score() == 21:
            # У игрока ровно 21
            player_cards = game.get_player_cards()
            dealer_cards = game.get_dealer_cards()
            player_score = game.get_player_score()
            dealer_score = game.get_dealer_score()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "win")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: {player_score}\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: {dealer_score}\n\n"
            text += "🎉 У вас 21! Вы выиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await callback_query.message.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        # Показываем обновленное состояние
        await show_game_state_edit(callback_query.message, game)
        await callback_query.answer()
        
    elif callback_query.data == "stand":
        # Анимация игры дилера
        temp_msg1 = await callback_query.message.answer("🤖 Дилер играет...")
        await asyncio.sleep(1)
        
        # Игрок останавливается, дилер играет
        game.dealer_play()
        
        # Анимация карт дилера
        dealer_cards = game.get_dealer_cards()
        if len(dealer_cards) > 2:
            temp_msg2 = await callback_query.message.answer("🤖 Дилер берет карты...")
            await asyncio.sleep(1)
            await temp_msg2.delete()
        
        # Удаляем временное сообщение
        await temp_msg1.delete()
        
        # Определяем результат
        result = game.get_result()
        player_cards = game.get_player_cards()
        player_score = game.get_player_score()
        dealer_score = game.get_dealer_score()
        
        # Обновляем рейтинг
        username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
        rating_system.update_rating(user_id, username, result)
        
        text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
        text += f"📊 Ваши очки: {player_score}\n\n"
        text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
        text += f"📊 Очки дилера: {dealer_score}\n\n"
        
        if result == "win":
            text += "🎉 Поздравляем! Вы выиграли!"
        elif result == "lose":
            text += "😞 Вы проиграли!"
        else:
            text += "🤝 Ничья!"
        
        # Создаем кнопки для повторной игры
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
            [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
        ])
        
        await callback_query.message.edit_text(text, reply_markup=keyboard)
        await callback_query.answer()
    
    elif callback_query.data == "play_again":
        # Начинаем новую игру
        user_id = callback_query.from_user.id
        
        # Создаем новую игру для пользователя
        user_games[user_id] = BlackjackGame()
        game = user_games[user_id]
        
        # Раздаем начальные карты
        game.deal_initial_cards()
        
        await state.set_state(GameStates.playing)
        
        # Анимация раздачи карт с редактированием существующего сообщения
        msg = await animate_card_dealing_edit(callback_query.message, game, is_initial=True)
        
        # Проверяем на блэкджек сразу после раздачи
        if game.is_blackjack() and game.is_dealer_blackjack():
            # Оба игрока имеют блэкджек - ничья
            player_cards = game.get_player_cards()
            dealer_cards = game.get_dealer_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "tie")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
            text += "🤝 Ничья! Оба игрока имеют блэкджек!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        elif game.is_blackjack():
            # У игрока блэкджек
            player_cards = game.get_player_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "win")
            
            text = f"🎯 Ваши карты: {' '.join(player_cards)}\n"
            text += f"📊 Ваши очки: 21 (Блэкджек!)\n\n"
            text += "🎉 Поздравляем! У вас блэкджек! Вы выиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        elif game.is_dealer_blackjack():
            # У дилера блэкджек
            dealer_cards = game.get_dealer_cards()
            
            # Обновляем рейтинг
            username = callback_query.from_user.username or callback_query.from_user.first_name or "Unknown"
            rating_system.update_rating(user_id, username, "lose")
            
            text = f"🎯 Ваши карты: {' '.join(game.get_player_cards())}\n"
            text += f"📊 Ваши очки: {game.get_player_score()}\n\n"
            text += f"🤖 Карты дилера: {' '.join(dealer_cards)}\n"
            text += f"📊 Очки дилера: 21 (Блэкджек!)\n\n"
            text += "😞 У дилера блэкджек! Вы проиграли!"
            
            # Создаем кнопки для повторной игры
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play_again")],
                [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")]
            ])
            
            await msg.edit_text(text, reply_markup=keyboard)
            await callback_query.answer()
            return
        
        # Показываем карты и предлагаем действия
        await show_game_state_edit(msg, game)
        await callback_query.answer()
    
    elif callback_query.data == "menu":
        # Возвращаемся в главное меню
        username = callback_query.from_user.username or callback_query.from_user.first_name or "Игрок"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Играть", callback_data="play_game")],
            [InlineKeyboardButton(text="🏆 Мой рейтинг", callback_data="my_rating")],
            [InlineKeyboardButton(text="📊 Таблица лидеров", callback_data="leaderboard")],
            [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
            [InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help_menu")]
        ])
        
        welcome_text = (
            f"🎰 <b>Добро пожаловать в игру Блэкджек, {username}!</b>\n\n"
            "Выберите действие из меню ниже:"
        )
        
        await callback_query.message.edit_text(welcome_text, reply_markup=keyboard, parse_mode="HTML")
        await callback_query.answer()
    

@dp.message(Command("play"))
async def cmd_play(message: types.Message, state: FSMContext):
    """Обработчик команды /play - для обратной совместимости"""
    await start_game(message, state)

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Обработчик команды /help"""
    await message.answer(
        "🎮 Доступные команды:\n\n"
        "/start - Начать работу с ботом\n"
        "/play - Начать новую игру в блэкджек\n"
        "/help - Показать это сообщение\n\n"
        "🎯 В игре:\n"
        "• Нажмите 'Взять карту' чтобы взять еще одну карту\n"
        "• Нажмите 'Остановиться' чтобы завершить ход\n"
        "• Цель - набрать 21 очко или быть ближе к 21, чем дилер"
    )

async def main():
    """Основная функция для запуска бота"""
    print("Бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
