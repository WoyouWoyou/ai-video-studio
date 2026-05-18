import secrets


ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


def generate(_: str, size: int) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(size))


def new_project_id() -> str:
    return generate("0123456789abcdefghijklmnopqrstuvwxyz", 10)


def new_scene_id() -> str:
    return f"scene_{generate('0123456789abcdefghijklmnopqrstuvwxyz', 8)}"


def new_overlay_id() -> str:
    return f"ov_{generate('0123456789abcdefghijklmnopqrstuvwxyz', 8)}"


def new_job_id() -> str:
    return f"job_{generate('0123456789abcdefghijklmnopqrstuvwxyz', 12)}"
