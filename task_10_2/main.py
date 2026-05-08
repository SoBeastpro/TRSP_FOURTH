import logging
from typing import Optional
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field, EmailStr, field_validator

# Настройка логирования (согласно РТ)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Задание 10.2: Валидация данных и обработка ошибок")

# 1. Модель ответа на ошибку валидации (Pydantic)
class ValidationErrorResponse(BaseModel):
    status_code: int
    error_message: str
    error_details: list[dict]

# 2. Модель пользователя с валидацией (согласно ТЗ)
class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: int = Field(..., gt=18, lt=100)  # conint(gt=18) в Pydantic v2
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=16)  # constr в v2
    phone: Optional[str] = Field(default='Unknown', pattern=r'^\+?[0-9\s\-\(\)]{7,}$')

    # Кастомный валидатор для имени пользователя
    @field_validator('username')
    @classmethod
    def username_must_be_alphanumeric(cls, v: str) -> str:
        if not v.replace('_', '').isalnum():
            raise ValueError('Username должен содержать только буквы, цифры и подчёркивания')
        return v

# 3. Кастомный обработчик ошибок валидации
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Перехватывает все ошибки валидации Pydantic и возвращает форматированный ответ."""
    logger.error(f"Validation error: {exc.errors()}")
    
    # Формируем понятные детали ошибок
    error_details = []
    for err in exc.errors():
        error_details.append({
            "field": ".".join(str(loc) for loc in err["loc"] if loc != "body"),
            "message": err["msg"],
            "type": err["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(ValidationErrorResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_message="Ошибка валидации данных",
            error_details=error_details
        ))
    )

# 4. Эндпоинт регистрации пользователя
@app.post(
    "/register",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация пользователя",
    description="Создаёт нового пользователя с валидацией данных",
    responses={
        status.HTTP_201_CREATED: {"model": User},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ValidationErrorResponse}
    }
)
async def register_user(user: User):
    """Эндпоинт принимает валидные данные пользователя и возвращает их."""
    logger.info(f"Успешная регистрация: {user.username}")
    return user

# 5. Тестовый эндпоинт для демонстрации разных ошибок
@app.post("/validate-demo")
async def validate_demo(data: dict):
    """Демонстрация ручной валидации с кастомными ошибками."""
    errors = []
    
    # Пример ручной проверки
    if "email" in data and "@" not in data["email"]:
        errors.append({"field": "email", "message": "Некорректный формат email"})
    
    if "age" in data and (not isinstance(data["age"], int) or data["age"] <= 0):
        errors.append({"field": "age", "message": "Возраст должен быть положительным числом"})
    
    if errors:
        raise RequestValidationError(errors)  # Триггерит наш хендлер
    
    return {"status": "ok", "data": data}