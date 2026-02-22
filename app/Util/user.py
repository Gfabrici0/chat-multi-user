import os

from flask import request, jsonify
import requests
import jwt
from flask.cli import load_dotenv

load_dotenv()

domain = os.getenv("AUTH0_DOMAIN")

def get_access_token():
    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return jsonify("Missing or invalid authorization header"), 401

    return token.split(" ")[1]


def decode_token_to_get_user_id():
    return build_user_information()


def decode(token):
    return jwt.decode(
        token,
        options={"verify_signature": False}
    )


def build_user_information():
    token = get_access_token()
    user_info = get_userinfo(token)

    return {
        "user_id": user_info.get("sub"),
        "name": user_info.get("name"),
        "picture": user_info.get("picture")
    }


def get_userinfo(access_token: str):
    response = requests.get(
        f"https://{domain}/userinfo",
        headers={
            "Authorization": f"Bearer {access_token}"
        },
        timeout=5
    )

    response.raise_for_status()
    return response.json()