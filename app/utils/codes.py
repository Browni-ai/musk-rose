import random

_CHARSET = "BCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_room_code(length: int = 6) -> str:
    return "".join(random.choice(_CHARSET) for _ in range(length))
