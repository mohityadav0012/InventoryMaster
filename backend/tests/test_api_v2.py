import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.database import Base, get_db
from app.core.config import settings

# Setup test database (SQLite for simplicity in tests)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_create_product():
    response = client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Test Product", "sku": "PROD001", "price": "19.99", "stock_quantity": 10}
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Test Product"
    assert response.json()["sku"] == "PROD001"

def test_duplicate_sku():
    client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Product 1", "sku": "DUP_SKU", "price": "10.00", "stock_quantity": 5}
    )
    response = client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Product 2", "sku": "DUP_SKU", "price": "20.00", "stock_quantity": 5}
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]

def test_create_customer():
    response = client.post(
        f"{settings.API_V1_STR}/customers/",
        json={"name": "John Doe", "email": "john@example.com"}
    )
    assert response.status_code == 201
    assert response.json()["email"] == "john@example.com"

def test_duplicate_email():
    client.post(
        f"{settings.API_V1_STR}/customers/",
        json={"name": "User 1", "email": "dup@example.com"}
    )
    response = client.post(
        f"{settings.API_V1_STR}/customers/",
        json={"name": "User 2", "email": "dup@example.com"}
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]
