import logging

from flask import Blueprint, jsonify
from flask_socketio import emit

from app import socketio
from app.Config.auth.auth import require_auth, require_socket_ticket
from app.Service.Ticket.ticket import create_ticket, consume_ticket
from app.Service.User.user import get_user_info

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

bp = Blueprint('chat', __name__)

@bp.route('/ticket', methods=['POST'])
@require_auth
def generate_ticket():
    logging.info("Solicitação pra gerar ticket")
    ticket = create_ticket()
    return jsonify({"ticket": ticket})

@bp.route('/user/info', methods=['GET'])
@require_auth
def user_info():
    logging.info("Solicitação pra pegar info do usuário")
    info = get_user_info()
    return jsonify(info)

@socketio.on("connect")
@require_socket_ticket(consume_ticket)
def on_connect(auth):
    logging.info("Se conectou aqui!!! auth: %s", auth)
    emit("connected", "Conectado com sucesso!")

# @socketio.on("join")
# def handle_join(data):
#     logging.info("Usuário chamou o join!!!")
#     emit("joined", "Você entrou na sala!")
#
# @socketio.on("disconnect")
# def handle_disconnect():
#     logging.info("Se desconectou aqui!!!")
#     emit("disconnected", "Você se desconectou!")