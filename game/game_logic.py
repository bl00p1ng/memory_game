"""
Lógica de negocio para el juego de memoria.

Este módulo implementa la lógica principal del juego, incluyendo la gestión
del estado del juego y el sistema de puntuaciones.
"""

import random
from typing import List, Dict, Any, Optional
from .models import GameState, ScoreEntry


class MemoryGameManager:
    """Gestor principal del juego de memoria."""
    
    def __init__(self):
        """Inicializa el gestor del juego."""
        self.current_game: Optional[GameState] = None
        self.leaderboard: List[ScoreEntry] = []
    
    def start_new_game(self) -> Dict[str, Any]:
        """
        Inicia una nueva partida del juego.
        
        Returns:
            Dict[str, Any]: Estado inicial del juego mezclado aleatoriamente.
        """
        self.current_game = GameState()
        self._shuffle_cards()
        return self.current_game.to_dict()
    
    def _shuffle_cards(self) -> None:
        """Mezcla las cartas del juego aleatoriamente."""
        if self.current_game:
            random.shuffle(self.current_game.cards)
            # Actualiza los IDs después de mezclar para mantener consistencia
            for i, card in enumerate(self.current_game.cards):
                card.id = i
    
    def flip_card(self, card_id: int) -> Dict[str, Any]:
        """
        Procesa el volteo de una carta.
        
        Args:
            card_id (int): ID de la carta a voltear.
            
        Returns:
            Dict[str, Any]: Respuesta con el estado actualizado del juego.
        """
        if not self.current_game:
            return {"error": "No hay juego activo"}
        
        if not self.current_game.can_flip_card(card_id):
            return {"error": "No se puede voltear esta carta"}
        
        # Voltea la carta
        self.current_game.flip_card(card_id)
        
        # Si hay dos cartas volteadas, verifica si coinciden
        response = {"success": True, "game_state": self.current_game.to_dict()}
        
        if len(self.current_game.flipped_cards) == 2:
            is_match = self.current_game.check_for_match()
            response["is_match"] = is_match
            
            if not is_match:
                response["hide_after_delay"] = True
            
            # Actualiza el estado después de verificar el match
            response["game_state"] = self.current_game.to_dict()
        
        return response
    
    def hide_flipped_cards(self) -> Dict[str, Any]:
        """
        Oculta las cartas volteadas que no coincidieron.
        
        Returns:
            Dict[str, Any]: Estado actualizado del juego.
        """
        if self.current_game:
            self.current_game.hide_flipped_cards()
            return {"success": True, "game_state": self.current_game.to_dict()}
        return {"error": "No hay juego activo"}
    
    def get_current_game_state(self) -> Optional[Dict[str, Any]]:
        """
        Obtiene el estado actual del juego.
        
        Returns:
            Optional[Dict[str, Any]]: Estado del juego o None si no hay juego activo.
        """
        if self.current_game:
            return self.current_game.to_dict()
        return None
    
    def save_score(self, name: str, attempts: int, time: int) -> bool:
        """
        Guarda una puntuación en el leaderboard si califica.
        
        Args:
            name (str): Nombre del jugador.
            attempts (int): Número de intentos realizados.
            time (int): Tiempo en segundos.
            
        Returns:
            bool: True si la puntuación fue guardada, False en caso contrario.
        """
        # Valida el nombre
        if not name or len(name.strip()) == 0 or len(name.strip()) > 20:
            return False
        
        # Crea la nueva entrada
        new_entry = ScoreEntry(name.strip(), attempts, time)
        
        # Añade al leaderboard y ordena
        self.leaderboard.append(new_entry)
        self._sort_leaderboard()
        
        # Mantiene solo las mejores 5 puntuaciones
        if len(self.leaderboard) > 5:
            self.leaderboard = self.leaderboard[:5]
        
        return True
    
    def _sort_leaderboard(self) -> None:
        """Ordena el leaderboard por criterio de puntuación."""
        self.leaderboard.sort(key=lambda x: (x.attempts, x.time))
    
    def get_leaderboard(self) -> List[Dict[str, Any]]:
        """
        Obtiene el leaderboard ordenado.
        
        Returns:
            List[Dict[str, Any]]: Lista de las mejores puntuaciones.
        """
        return [entry.to_dict() for entry in self.leaderboard]
    
    def is_score_qualifying(self, attempts: int, time: int) -> bool:
        """
        Verifica si una puntuación califica para el leaderboard.
        
        Args:
            attempts (int): Número de intentos.
            time (int): Tiempo en segundos.
            
        Returns:
            bool: True si la puntuación califica para el top 5.
        """
        if len(self.leaderboard) < 5:
            return True
        
        # Compara con la peor puntuación del top 5
        worst_entry = self.leaderboard[-1]
        return (attempts < worst_entry.attempts or 
                (attempts == worst_entry.attempts and time < worst_entry.time))


# Instancia global del gestor del juego
game_manager = MemoryGameManager()