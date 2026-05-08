import pytest
from fastapi import status

# Тесты для POST /users (создание пользователя)
class TestCreateUser:
    def test_create_user_success(self, client):
        """Успешное создание пользователя"""
        response = client.post("/users", json={
            "username": "alice_dev",
            "email": "alice@example.com",
            "age": 25
        })
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["id"] == 1
        assert data["username"] == "alice_dev"
        assert data["email"] == "alice@example.com"
        assert data["age"] == 25

    def test_create_user_duplicate_email(self, client):
        """Попытка создать пользователя с существующим email"""
        # Сначала создаём пользователя
        client.post("/users", json={
            "username": "alice",
            "email": "alice@example.com",
            "age": 25
        })
        # Пытаемся создать ещё одного с тем же email
        response = client.post("/users", json={
            "username": "alice2",
            "email": "alice@example.com",
            "age": 30
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email уже существует" in response.json()["detail"]

    def test_create_user_validation_error(self, client):
        """Ошибка валидации: короткое имя"""
        response = client.post("/users", json={
            "username": "ab",  # < 3 символов
            "email": "test@example.com",
            "age": 25
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_user_invalid_email(self, client):
        """Ошибка валидации: некорректный email"""
        response = client.post("/users", json={
            "username": "test_user",
            "email": "not-an-email",
            "age": 25
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_user_invalid_age(self, client):
        """Ошибка валидации: возраст <= 0"""
        response = client.post("/users", json={
            "username": "test_user",
            "email": "test@example.com",
            "age": -5
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

# Тесты для GET /users/{user_id} (получение пользователя)
class TestGetUser:
    def test_get_user_success(self, client):
        """Успешное получение существующего пользователя"""
        # Сначала создаём пользователя
        create_resp = client.post("/users", json={
            "username": "bob",
            "email": "bob@example.com",
            "age": 30
        })
        user_id = create_resp.json()["id"]
        
        # Получаем его
        response = client.get(f"/users/{user_id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["username"] == "bob"
        assert data["email"] == "bob@example.com"

    def test_get_user_not_found(self, client):
        """Попытка получить несуществующего пользователя"""
        response = client.get("/users/999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "не найден" in response.json()["detail"]

# Тесты для DELETE /users/{user_id} (удаление пользователя)
class TestDeleteUser:
    def test_delete_user_success(self, client):
        """Успешное удаление пользователя"""
        # Создаём пользователя
        create_resp = client.post("/users", json={
            "username": "charlie",
            "email": "charlie@example.com",
            "age": 40
        })
        user_id = create_resp.json()["id"]
        
        # Удаляем
        response = client.delete(f"/users/{user_id}")
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Проверяем, что пользователя больше нет
        get_resp = client.get(f"/users/{user_id}")
        assert get_resp.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_user_not_found(self, client):
        """Попытка удалить несуществующего пользователя"""
        response = client.delete("/users/999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "не найден" in response.json()["detail"]

    def test_delete_then_get(self, client):
        """Цепочка: создать → удалить → попытаться получить"""
        # Создаём
        create_resp = client.post("/users", json={
            "username": "diana",
            "email": "diana@example.com",
            "age": 28
        })
        user_id = create_resp.json()["id"]
        
        # Удаляем
        delete_resp = client.delete(f"/users/{user_id}")
        assert delete_resp.status_code == status.HTTP_204_NO_CONTENT
        
        # Пытаемся получить — должно быть 404
        get_resp = client.get(f"/users/{user_id}")
        assert get_resp.status_code == status.HTTP_404_NOT_FOUND

# Интеграционные тесты (сценарии использования)
class TestUserWorkflow:
    def test_full_lifecycle(self, client):
        """Полный цикл: создать → получить → удалить → проверить удаление"""
        # 1. Создаём
        resp_create = client.post("/users", json={
            "username": "eve",
            "email": "eve@example.com",
            "age": 35
        })
        assert resp_create.status_code == status.HTTP_201_CREATED
        user_id = resp_create.json()["id"]
        
        # 2. Получаем
        resp_get = client.get(f"/users/{user_id}")
        assert resp_get.status_code == status.HTTP_200_OK
        assert resp_get.json()["username"] == "eve"
        
        # 3. Удаляем
        resp_delete = client.delete(f"/users/{user_id}")
        assert resp_delete.status_code == status.HTTP_204_NO_CONTENT
        
        # 4. Проверяем, что удалён
        resp_get_after = client.get(f"/users/{user_id}")
        assert resp_get_after.status_code == status.HTTP_404_NOT_FOUND