import pytest
from faker import Faker

fake = Faker("ru_RU")  # Генерация данных на русском

#Тесты для POST /users (создание пользователя)
@pytest.mark.asyncio
class TestCreateUserAsync:
    async def test_create_user_success(self, async_client):
        """Успешное создание пользователя с данными из Faker"""
        username = fake.user_name()
        age = fake.random_int(min=18, max=80)
        
        response = await async_client.post("/users", json={
            "username": username,
            "age": age
        })
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == 1
        assert data["username"] == username
        assert data["age"] == age

    async def test_create_user_validation_short_username(self, async_client):
        """Ошибка валидации: username < 3 символов"""
        response = await async_client.post("/users", json={
            "username": "ab",  # < 3 символов
            "age": 25
        })
        assert response.status_code == 422

    async def test_create_user_validation_invalid_age(self, async_client):
        """Ошибка валидации: age <= 0"""
        response = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": -5  # <= 0
        })
        assert response.status_code == 422

    async def test_create_user_boundary_age_min(self, async_client):
        """Граничное значение: age = 1 (минимально допустимое)"""
        response = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 1
        })
        assert response.status_code == 201

    async def test_create_user_boundary_age_max(self, async_client):
        """Граничное значение: age = 149 (максимально допустимое)"""
        response = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 149
        })
        assert response.status_code == 201

#Тесты для GET /users/{user_id} (получение пользователя)
@pytest.mark.asyncio
class TestGetUserAsync:
    async def test_get_user_success(self, async_client):
        """Успешное получение существующего пользователя"""
        # Сначала создаём пользователя
        create_resp = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 30
        })
        user_id = create_resp.json()["id"]
        
        # Получаем его
        response = await async_client.get(f"/users/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id

    async def test_get_user_not_found(self, async_client):
        """Попытка получить несуществующего пользователя"""
        response = await async_client.get("/users/999")
        assert response.status_code == 404
        assert "не найден" in response.json()["detail"]

    async def test_get_user_after_delete(self, async_client):
        """Попытка получить пользователя после удаления"""
        # Создаём
        create_resp = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 40
        })
        user_id = create_resp.json()["id"]
        
        # Удаляем
        await async_client.delete(f"/users/{user_id}")
        
        # Пытаемся получить — должно быть 404
        response = await async_client.get(f"/users/{user_id}")
        assert response.status_code == 404

#Тесты для DELETE /users/{user_id} (удаление пользователя)
@pytest.mark.asyncio
class TestDeleteUserAsync:
    async def test_delete_user_success(self, async_client):
        """Успешное удаление пользователя"""
        # Создаём пользователя
        create_resp = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 25
        })
        user_id = create_resp.json()["id"]
        
        # Удаляем
        response = await async_client.delete(f"/users/{user_id}")
        assert response.status_code == 204
        
        # Проверяем, что пользователя больше нет
        get_resp = await async_client.get(f"/users/{user_id}")
        assert get_resp.status_code == 404

    async def test_delete_user_not_found(self, async_client):
        """Попытка удалить несуществующего пользователя"""
        response = await async_client.delete("/users/999")
        assert response.status_code == 404
        assert "не найден" in response.json()["detail"]

    async def test_delete_twice(self, async_client):
        """Повторное удаление того же пользователя"""
        # Создаём и удаляем
        create_resp = await async_client.post("/users", json={
            "username": fake.user_name(),
            "age": 35
        })
        user_id = create_resp.json()["id"]
        await async_client.delete(f"/users/{user_id}")
        
        # Повторное удаление — должно быть 404
        response = await async_client.delete(f"/users/{user_id}")
        assert response.status_code == 404

#тесты
@pytest.mark.asyncio
class TestUserWorkflowAsync:
    async def test_full_lifecycle_with_faker(self, async_client):
        """Полный цикл: создать → получить → удалить → проверить удаление"""
        username = fake.user_name()
        age = fake.random_int(min=20, max=60)
        
        # 1. Создаём
        resp_create = await async_client.post("/users", json={
            "username": username,
            "age": age
        })
        assert resp_create.status_code == 201
        user_id = resp_create.json()["id"]
        
        # 2. Получаем
        resp_get = await async_client.get(f"/users/{user_id}")
        assert resp_get.status_code == 200
        assert resp_get.json()["username"] == username
        
        # 3. Удаляем
        resp_delete = await async_client.delete(f"/users/{user_id}")
        assert resp_delete.status_code == 204
        
        # 4. Проверяем, что удалён
        resp_get_after = await async_client.get(f"/users/{user_id}")
        assert resp_get_after.status_code == 404

    async def test_multiple_users_isolation(self, async_client):
        """Создание нескольких пользователей с разными данными из Faker"""
        users = []
        for _ in range(3):
            resp = await async_client.post("/users", json={
                "username": fake.user_name(),
                "age": fake.random_int(min=18, max=80)
            })
            assert resp.status_code == 201
            users.append(resp.json())
        
        # Проверяем, что все пользователи созданы с уникальными ID
        ids = [u["id"] for u in users]
        assert len(ids) == len(set(ids)), "ID должны быть уникальными"
        
        # Проверяем, что можем получить каждого
        for user in users:
            resp = await async_client.get(f"/users/{user['id']}")
            assert resp.status_code == 200
            assert resp.json()["username"] == user["username"]