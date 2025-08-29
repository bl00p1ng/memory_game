"""
Modelos de datos para el juego de memoria.

Este módulo define las estructuras de datos y clases necesarias para
representar el estado del juego y las puntuaciones del leaderboard.
"""

from datetime import datetime
from typing import List, Dict, Any


class Card:
    """Representa una carta individual del juego de memoria."""
    
    def __init__(self, card_id: int, symbol: str):
        """
        Inicializa una nueva carta.
        
        Args:
            card_id (int): Identificador único de la carta.
            symbol (str): Símbolo emoji que representa la carta.
        """
        self.id = card_id
        self.symbol = symbol
        self.state = "hidden"  # hidden, flipped, matched
    
    def flip(self) -> None:
        """Cambia el estado de la carta a volteada."""
        if self.state == "hidden":
            self.state = "flipped"
    
    def hide(self) -> None:
        """Cambia el estado de la carta a oculta."""
        if self.state == "flipped":
            self.state = "hidden"
    
    def match(self) -> None:
        """Marca la carta como emparejada."""
        self.state = "matched"
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte la carta a diccionario.
        
        Returns:
            Dict[str, Any]: Representación en diccionario de la carta.
        """
        return {
            "id": self.id,
            "symbol": self.symbol,
            "state": self.state
        }


class GameState:
    """Maneja el estado completo del juego de memoria."""
    
    def __init__(self):
        """Inicializa un nuevo estado de juego."""
        self.cards: List[Card] = []
        self.flipped_cards: List[int] = []
        self.attempts = 0
        self.start_time = datetime.now()
        self.is_complete = False
        self.matches_found = 0
        self._initialize_cards()
    
    def _initialize_cards(self) -> None:
        """Inicializa las 16 cartas del juego con 8 pares de símbolos."""
        symbols = ["🐱", "🐶", "🦊", "🐯", "🦁", "🐸", "🐼", "🐨"]
        # Crea pares duplicando cada símbolo
        all_symbols = symbols + symbols
        
        # Crea las cartas con IDs únicos
        for i, symbol in enumerate(all_symbols):
            self.cards.append(Card(i, symbol))
    
    def get_card_by_id(self, card_id: int) -> Card:
        """
        Obtiene una carta por su ID.
        
        Args:
            card_id (int): ID de la carta a buscar.
            
        Returns:
            Card: La carta correspondiente al ID.
            
        Raises:
            ValueError: Si no se encuentra la carta con el ID especificado.
        """
        for card in self.cards:
            if card.id == card_id:
                return card
        raise ValueError(f"Carta con ID {card_id} no encontrada")
    
    def can_flip_card(self, card_id: int) -> bool:
        """
        Verifica si una carta puede ser volteada.
        
        Args:
            card_id (int): ID de la carta a verificar.
            
        Returns:
            bool: True si la carta puede ser volteada, False en caso contrario.
        """
        card = self.get_card_by_id(card_id)
        return (card.state == "hidden" and 
                len(self.flipped_cards) < 2 and 
                card_id not in self.flipped_cards)
    
    def flip_card(self, card_id: int) -> None:
        """
        Voltea una carta y la añade a la lista de cartas volteadas.
        
        Args:
            card_id (int): ID de la carta a voltear.
        """
        if self.can_flip_card(card_id):
            card = self.get_card_by_id(card_id)
            card.flip()
            self.flipped_cards.append(card_id)
    
    def check_for_match(self) -> bool:
        """
        Verifica si hay un par de cartas volteadas que coincidan.
        
        Returns:
            bool: True si las cartas coinciden, False en caso contrario.
        """
        if len(self.flipped_cards) == 2:
            card1 = self.get_card_by_id(self.flipped_cards[0])
            card2 = self.get_card_by_id(self.flipped_cards[1])
            
            if card1.symbol == card2.symbol:
                # Las cartas coinciden
                card1.match()
                card2.match()
                self.matches_found += 1
                self.flipped_cards = []
                
                # Verifica si el juego está completo
                if self.matches_found == 8:
                    self.is_complete = True
                
                return True
            else:
                # Las cartas no coinciden, se incrementa el contador de intentos
                # SOLO cuando no hay match, no cuando se voltea la primera carta
                self.attempts += 1
                return False
        
        return False
    
    def hide_flipped_cards(self) -> None:
        """Oculta las cartas que están volteadas pero no emparejadas."""
        for card_id in self.flipped_cards:
            card = self.get_card_by_id(card_id)
            card.hide()
        self.flipped_cards = []
    
    def get_game_time(self) -> int:
        """
        Calcula el tiempo transcurrido del juego en segundos.
        
        Returns:
            int: Tiempo de juego en segundos.
        """
        return int((datetime.now() - self.start_time).total_seconds())
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el estado del juego a diccionario.
        
        Returns:
            Dict[str, Any]: Representación completa del estado del juego.
        """
        return {
            "cards": [card.to_dict() for card in self.cards],
            "flipped_cards": self.flipped_cards,
            "attempts": self.attempts,
            "time": self.get_game_time(),
            "is_complete": self.is_complete,
            "matches_found": self.matches_found
        }


class ScoreEntry:
    """Representa una entrada en el leaderboard de puntuaciones."""
    
    def __init__(self, name: str, attempts: int, time: int):
        """
        Inicializa una nueva entrada de puntuación.
        
        Args:
            name (str): Nombre del jugador.
            attempts (int): Número de intentos realizados.
            time (int): Tiempo en segundos para completar el juego.
        """
        self.name = name
        self.attempts = attempts
        self.time = time
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte la entrada de puntuación a diccionario.
        
        Returns:
            Dict[str, Any]: Representación de la puntuación.
        """
        return {
            "name": self.name,
            "attempts": self.attempts,
            "time": self.time,
            "date": self.date
        }