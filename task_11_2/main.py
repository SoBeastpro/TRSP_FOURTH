from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field

app = FastAPI(title="Задание 11.2: Асинхронные тесты")

# 🔹 In-memory хранилище
db: dict[int, dict] = {}
_next_id = 1

# 🔹 Pydantic модели
class UserIn(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: int = Field(..., gt=0, lt=150)

class UserOut(BaseModel):
    id: int
    username: str
    age: int

    class Config:
        from_attributes = True

# 🔹 Эндпоинт 1: Создание пользователя (POST /users)
@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserIn):
    global _next_id
    user_id = _next_id
    _next_id += 1
    db[user_id] = user.model_dump()
    return {"id": user_id, **db[user_id]}

# 🔹 Эндпоинт 2: Получение пользователя по ID (GET /users/{user_id})
@app.get("/users/{user_id}", response_model=UserOut)
async def get_user(user_id: int):
    if user_id not in db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return {"id": user_id, **db[user_id]}

# 🔹 Эндпоинт 3: Удаление пользователя (DELETE /users/{user_id})
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    if db.pop(user_id, None) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# 🔹 Утилита для очистки БД (используется в тестах)
def clear_db():
    global db, _next_id
    db.clear()
    _next_id = 1