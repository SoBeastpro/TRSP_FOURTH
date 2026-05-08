import pytest
import httpx
from httpx import ASGITransport
from main import app, clear_db

@pytest.fixture(autouse=True)
def clean_database():
    """Автоматическая очистка БД до и после каждого теста."""
    clear_db()
    yield
    clear_db()

@pytest.fixture
async def async_client():
    """Фикстура: создаёт асинхронный httpx.AsyncClient с ASGITransport."""
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client