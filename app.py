from flask import Flask
from game.routes import game_bp


def create_app():
    """
    Crea y configura la aplicación Flask.
    
    Returns:
        Flask: La instancia configurada de la aplicación Flask.
    """
    app = Flask(__name__)
    app.secret_key = 'memory_game_secret_key_2024'
    
    # Registra el blueprint de rutas del juego
    app.register_blueprint(game_bp)
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001)