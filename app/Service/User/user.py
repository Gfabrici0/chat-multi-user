from app.Util.user import decode_token_to_get_user_id


def get_user_info():
    return decode_token_to_get_user_id()