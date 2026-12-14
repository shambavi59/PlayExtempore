"""Authentication routes (register, login, JWT)."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def auth_ping() -> dict[str, str]:
    return {"module": "auth", "status": "ready"}
