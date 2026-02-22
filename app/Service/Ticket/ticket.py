import logging

from app.Service.Redis.client import redis_client
from app.Util.user import decode_token_to_get_user_id
from app.Util.uuid import generate_random_uuid

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
PREFIX = "socket:ticket:"

def create_ticket():
    ticket = generate_random_uuid()
    user_info = decode_token_to_get_user_id()

    store_ticket(ticket, user_info.get("user_id"), ttl_seconds=100)

    logging.info(
        "generated ticket=%s for name=%s user_id=%s",
        ticket,
        user_info.get("name"),
        user_info.get("user_id"),
    )

    return ticket


def store_ticket(ticket: str, user_id: str, ttl_seconds: int = 100):
    client = redis_client()
    try:
        client.set(PREFIX + ticket, user_id, ex=ttl_seconds)
    finally:
        client.close()


def consume_ticket(ticket: str) -> str | None:
    client = redis_client()
    logging.info("Usuário enviou o ticket %s que será validado", ticket)
    try:
        key = PREFIX + ticket
        logging.info("key do ticket: %s", key)

        user_id = client.get(key)
        logging.info("user id: %s", user_id)

        if user_id:
            client.delete(key)
        return user_id
    finally:
        client.close()
