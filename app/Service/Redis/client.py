import os

from flask.cli import load_dotenv
from redis import Redis

load_dotenv()

host = os.getenv("REDIS_HOST")
port = int(os.getenv("REDIS_PORT"))

def redis_client():
    return Redis(host=host, port=port, decode_responses=True)

def close_redis_client(client):
    client.close()