import logging
from flask import Flask
from flask_socketio import SocketIO

socketio = SocketIO(cors_allowed_origins="*")

from .Controller.chat import bp

def create_app():
    logging.basicConfig(level=logging.INFO)

    app = Flask(__name__)
    socketio.init_app(app)
    app.register_blueprint(bp)

    return app