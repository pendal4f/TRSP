
from __future__ import annotations

from pathlib import Path
import re
from typing import List

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator

from models import User as UserId

BASE_DIR = Path(__file__).parent
INDEX_FILE = BASE_DIR / "index.html"

api = FastAPI()

# Task 1.4: instance for /users
user_instance = UserId(name="Ваше Имя и Фамилия", id=1)


class User(BaseModel):
    name: str
    age: int


class CalcRequest(BaseModel):
    num1: float
    num2: float


class Feedback(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    message: str = Field(..., min_length=10, max_length=500)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        # Reject any declensions of the banned words by substring match
        if re.search(r"(кринж|рофл|вайб)", value.lower()):
            raise ValueError("Использование недопустимых слов")
        return value


feedbacks: List[Feedback] = []


@api.get("/")
async def root(request: Request):
    accept = request.headers.get("accept", "")
    if "text/html" in accept and INDEX_FILE.exists():
        # Task 1.2/1.3: return HTML file via FileResponse
        return FileResponse(INDEX_FILE)
    # Task 1.1: JSON response
    return JSONResponse({"message": "Добро пожаловать в моё приложение FastAPI!"})


@api.post("/calculate")
async def calculate(payload: CalcRequest):
    return {"result": payload.num1 + payload.num2}


@api.get("/users")
async def get_user():
    return user_instance


@api.post("/user")
async def create_user(payload: User):
    return {"name": payload.name, "age": payload.age, "is_adult": payload.age >= 18}


@api.post("/feedback")
async def create_feedback(payload: Feedback):
    feedbacks.append(payload)
    return {"message": f"Спасибо, {payload.name}! Ваш отзыв сохранён."}


@api.get("/.well-known/appspecific/com.chrome.devtools.json")
async def chrome_devtools_manifest():
    return {"name": "fastapi-devtools", "version": "1.0"}
