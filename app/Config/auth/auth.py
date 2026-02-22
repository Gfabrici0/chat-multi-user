import asyncio
import logging
import os
from functools import wraps

from auth0_api_python import ApiClient, ApiClientOptions
from auth0_api_python.errors import BaseAuthError
from flask import request, jsonify, g, session

from socketio.exceptions import ConnectionRefusedError
from flask.cli import load_dotenv

from app.Util.user import get_access_token

load_dotenv()

api_client = ApiClient(ApiClientOptions(
    domain=os.getenv("AUTH0_DOMAIN"),
    audience=os.getenv("AUTH0_AUDIENCE"),
))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_access_token()

        try:
            claims = asyncio.run(api_client.verify_access_token(token))
            g.user_claims = claims
            return f(*args, **kwargs)
        except BaseAuthError as e:
            return (
                jsonify({"error": str(e)}),
                e.get_status_code(),
                e.get_headers()
            )
    return decorated_function

def require_socket_ticket(consume_ticket_fn):
    def decorator(handler):
        @wraps(handler)
        def wrapper(auth=None, *args, **kwargs):
            if session.get("user"):
                return handler(auth, *args, **kwargs)

            auth = auth or {}
            ticket = auth.get("token")

            if not ticket:
                logging.info("No ticket provided")
                raise ConnectionRefusedError("missing_ticket")

            user_id = consume_ticket_fn(ticket)
            if not user_id:
                logging.info("Invalid ticket: %s", ticket)
                raise ConnectionRefusedError("invalid_ticket")

            session["user"] = {"user_id": user_id}
            return handler(auth, *args, **kwargs)
        return wrapper
    return decorator
