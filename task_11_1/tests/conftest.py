import pytest
from fastapi.testclient import TestClient
from main import app, clear_db

@pytest.fixture
def client():
    """Фикстура: создаёт TestClient для тестирования приложения."""
    return TestClient(app)

@pytest.fixture(autouse=True)
def clean_database():
    """Автоматическая очистка БД до и после каждого теста."""
    clear_db()
    yield
    clear_db()