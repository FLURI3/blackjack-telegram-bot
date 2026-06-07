import random
from typing import List, Tuple

class BlackjackGame:
    """Класс для игры в блэкджек"""
    
    def __init__(self):
        """Инициализация новой игры"""
        self.deck = self._create_deck()
        self.player_cards = []
        self.dealer_cards = []
        self.game_over = False
    
    def _create_deck(self) -> List[Tuple[str, int]]:
        """Создает колоду карт"""
        suits = ['♠', '♥', '♦', '♣']
        ranks = [
            ('A', 11), ('2', 2), ('3', 3), ('4', 4), ('5', 5), ('6', 6),
            ('7', 7), ('8', 8), ('9', 9), ('10', 10), ('J', 10), ('Q', 10), ('K', 10)
        ]
        
        deck = []
        for suit in suits:
            for rank, value in ranks:
                deck.append((f"{rank}{suit}", value))
        
        random.shuffle(deck)
        return deck
    
    def _deal_card(self) -> Tuple[str, int]:
        """Раздает одну карту из колоды"""
        if not self.deck:
            # Если колода пуста, создаем новую
            self.deck = self._create_deck()
        
        return self.deck.pop()
    
    def deal_initial_cards(self):
        """Раздает начальные карты игроку и дилеру"""
        # Раздаем по 2 карты каждому
        for _ in range(2):
            self.player_cards.append(self._deal_card())
            self.dealer_cards.append(self._deal_card())
    
    def deal_card_with_animation(self, to_player: bool = True):
        """Раздает одну карту с возможностью анимации"""
        card = self._deal_card()
        if to_player:
            self.player_cards.append(card)
        else:
            self.dealer_cards.append(card)
        return card
    
    def is_dealer_blackjack(self) -> bool:
        """Проверяет, есть ли у дилера блэкджек (21 с двумя картами)"""
        return (len(self.dealer_cards) == 2 and 
                self.get_dealer_score() == 21)
    
    def player_hit(self):
        """Игрок берет карту"""
        if not self.game_over:
            self.player_cards.append(self._deal_card())
    
    def dealer_play(self):
        """Дилер играет по правилам (берет карты до 17)"""
        while self.get_dealer_score() < 17 and not self.is_dealer_busted():
            self.dealer_cards.append(self._deal_card())
        self.game_over = True
    
    def get_player_cards(self) -> List[str]:
        """Возвращает карты игрока в виде строк"""
        return [card[0] for card in self.player_cards]
    
    def get_dealer_cards(self) -> List[str]:
        """Возвращает карты дилера в виде строк"""
        return [card[0] for card in self.dealer_cards]
    
    def get_player_score(self) -> int:
        """Подсчитывает очки игрока"""
        return self._calculate_score(self.player_cards)
    
    def get_dealer_score(self) -> int:
        """Подсчитывает очки дилера"""
        return self._calculate_score(self.dealer_cards)
    
    def _calculate_score(self, cards: List[Tuple[str, int]]) -> int:
        """Подсчитывает очки для набора карт"""
        score = 0
        aces = 0
        
        for card in cards:
            if card[1] == 11:  # Туз
                aces += 1
            score += card[1]
        
        # Обрабатываем тузы (могут быть 1 или 11)
        while score > 21 and aces > 0:
            score -= 10
            aces -= 1
        
        return score
    
    def is_player_busted(self) -> bool:
        """Проверяет, перебрал ли игрок"""
        return self.get_player_score() > 21
    
    def is_dealer_busted(self) -> bool:
        """Проверяет, перебрал ли дилер"""
        return self.get_dealer_score() > 21
    
    def is_blackjack(self) -> bool:
        """Проверяет, есть ли у игрока блэкджек (21 с двумя картами)"""
        return (len(self.player_cards) == 2 and 
                self.get_player_score() == 21)
    
    def get_result(self) -> str:
        """Определяет результат игры"""
        player_score = self.get_player_score()
        dealer_score = self.get_dealer_score()
        
        if self.is_player_busted():
            return "lose"
        elif self.is_dealer_busted():
            return "win"
        elif player_score > dealer_score:
            return "win"
        elif player_score < dealer_score:
            return "lose"
        else:
            return "tie"
    
    def reset_game(self):
        """Сбрасывает игру для новой партии"""
        self.deck = self._create_deck()
        self.player_cards = []
        self.dealer_cards = []
        self.game_over = False
