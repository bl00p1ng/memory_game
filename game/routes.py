"""
Rutas y endpoints de la aplicación de juego de memoria.

Este módulo define todas las rutas Flask necesarias para el funcionamiento
completo del juego de memoria, incluyendo la lógica de volteo de cartas
y gestión del leaderboard.
"""

from flask import Blueprint, render_template, request, jsonify
from .game_logic import game_manager


# Crea el blueprint para las rutas del juego
game_bp = Blueprint('game', __name__)


@game_bp.route('/')
def index():
    """
    Ruta principal que muestra la página de inicio del juego.
    
    Returns:
        str: Template renderizado con el estado inicial del juego.
    """
    # Inicia un nuevo juego automáticamente
    game_state = game_manager.start_new_game()
    return render_template('game.html', game_state=game_state)


@game_bp.route('/flip/<int:card_id>', methods=['POST'])
def flip_card(card_id):
    """
    Endpoint para voltear una carta específica.
    
    Args:
        card_id (int): ID de la carta a voltear.
        
    Returns:
        Response: JSON con el resultado del volteo y estado actualizado.
    """
    try:
        result = game_manager.flip_card(card_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": f"Error al voltear carta: {str(e)}"}), 500


@game_bp.route('/new-game', methods=['POST'])
def new_game():
    """
    Endpoint para iniciar una nueva partida.
    
    Returns:
        Response: JSON con el estado inicial de la nueva partida.
    """
    try:
        game_state = game_manager.start_new_game()
        return jsonify({"success": True, "game_state": game_state})
    except Exception as e:
        return jsonify({"error": f"Error al iniciar nuevo juego: {str(e)}"}), 500


@game_bp.route('/hide-cards', methods=['POST'])
def hide_cards():
    """
    Endpoint para ocultar las cartas volteadas que no coincidieron.
    
    Returns:
        Response: JSON con el estado actualizado después de ocultar cartas.
    """
    try:
        result = game_manager.hide_flipped_cards()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": f"Error al ocultar cartas: {str(e)}"}), 500


@game_bp.route('/leaderboard')
def leaderboard():
    """
    Ruta que muestra la tabla de puntuaciones.
    
    Returns:
        str: Template renderizado con las mejores puntuaciones.
    """
    scores = game_manager.get_leaderboard()
    return render_template('leaderboard.html', scores=scores)


@game_bp.route('/save-score', methods=['POST'])
def save_score():
    """
    Endpoint para guardar una nueva puntuación en el leaderboard.
    
    Expected JSON payload:
        {
            "name": "string",
            "attempts": int,
            "time": int
        }
    
    Returns:
        Response: JSON indicando si la puntuación fue guardada exitosamente.
    """
    try:
        data = request.get_json()
        
        # Valida que los datos requeridos estén presentes
        if not data or 'name' not in data or 'attempts' not in data or 'time' not in data:
            return jsonify({
                "error": "Datos incompletos. Se requiere name, attempts y time"
            }), 400
        
        name = data['name']
        attempts = data['attempts']
        time = data['time']
        
        # Valida tipos de datos
        if not isinstance(attempts, int) or not isinstance(time, int):
            return jsonify({
                "error": "attempts y time deben ser números enteros"
            }), 400
        
        # Verifica si la puntuación califica para el leaderboard
        qualifies = game_manager.is_score_qualifying(attempts, time)
        
        if qualifies:
            success = game_manager.save_score(name, attempts, time)
            if success:
                return jsonify({
                    "success": True, 
                    "message": "Puntuación guardada exitosamente",
                    "leaderboard": game_manager.get_leaderboard()
                })
            else:
                return jsonify({
                    "error": "Nombre inválido. Debe tener entre 1 y 20 caracteres"
                }), 400
        else:
            return jsonify({
                "success": False,
                "message": "La puntuación no califica para el top 5",
                "leaderboard": game_manager.get_leaderboard()
            })
            
    except Exception as e:
        return jsonify({"error": f"Error al guardar puntuación: {str(e)}"}), 500


@game_bp.route('/game-state')
def get_game_state():
    """
    Endpoint para obtener el estado actual del juego.
    
    Returns:
        Response: JSON con el estado actual del juego.
    """
    try:
        game_state = game_manager.get_current_game_state()
        if game_state:
            # Verifica manualmente si el juego debería estar completo
            if game_state['matches_found'] >= 8 and not game_state['is_complete']:
                game_manager.current_game.is_complete = True
                game_state = game_manager.get_current_game_state()
            
            return jsonify({"success": True, "game_state": game_state})
        else:
            return jsonify({"error": "No hay juego activo"}), 404
    except Exception as e:
        return jsonify({"error": f"Error al obtener estado: {str(e)}"}), 500