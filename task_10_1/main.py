import logging
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

# Настройка логирования (согласно примечанию ТЗ и РТ)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Задание 10.1: Кастомная обработка ошибок")

# 1. Pydantic модель для ответов об ошибках
class ErrorResponseModel(BaseModel):
    status_code: int
    error_message: str
    error_details: str

# 2. Пользовательские классы исключений
class ResourceNotFoundException(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class BusinessRuleException(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

# 3. Регистрация обработчиков исключений
@app.exception_handler(ResourceNotFoundException)
async def resource_not_found_handler(request: Request, exc: ResourceNotFoundException):
    logger.error(f"ResourceNotFoundException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(ErrorResponseModel(
            status_code=exc.status_code,
            error_message="Ресурс не найден",
            error_details=exc.detail
        ))
    )

@app.exception_handler(BusinessRuleException)
async def business_rule_handler(request: Request, exc: BusinessRuleException):
    logger.error(f"BusinessRuleException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(ErrorResponseModel(
            status_code=exc.status_code,
            error_message="Нарушение бизнес-логики",
            error_details=exc.detail
        ))
    )

# Глобальный обработчик (для любых непредвиденных ошибок)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Необработанное исключение: {exc}")
    return JSONResponse(
        status_code=500,
        content=jsonable_encoder(ErrorResponseModel(
            status_code=500,
            error_message="Внутренняя ошибка сервера",
            error_details="Произошла непредвиденная ошибка."
        ))
    )

# 4. Конечные точки API
@app.get("/items/{item_id}", responses={404: {"model": ErrorResponseModel}})
async def get_item(item_id: int):
    """Получение элемента. Вызывает ResourceNotFoundException, если item_id == 0."""
    if item_id == 0:
        raise ResourceNotFoundException(detail=f"Элемент с ID {item_id} не существует в базе.")
    return {"item_id": item_id, "title": f"Товар {item_id}"}

@app.post("/process", responses={400: {"model": ErrorResponseModel}})
async def process_data(payload: dict):
    """Обработка данных. Вызывает BusinessRuleException, если amount <= 0."""
    amount = payload.get("amount", 0)
    if amount <= 0:
        raise BusinessRuleException(detail=f"Сумма должна быть > 0. Получено: {amount}")
    return {"status": "success", "processed_amount": amount}