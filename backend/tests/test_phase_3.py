import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.database import Base, get_db
from app.core.config import settings
from uuid import UUID

# Setup test database (SQLite for simplicity in tests)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_phase3.db"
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

def test_order_creation_success():
    # 1. Create Customer
    customer_res = client.post(f"{settings.API_V1_STR}/customers/", json={"name": "Alice", "email": "alice@example.com"})
    customer_id = customer_res.json()["id"]

    # 2. Create Product
    product_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "Laptop", "sku": "LAP001", "price": "1000.00", "stock_quantity": 10})
    product_id = product_res.json()["id"]

    # 3. Create Order
    order_data = {
        "customer_id": customer_id,
        "items": [
            {"product_id": product_id, "quantity": 3}
        ]
    }
    response = client.post(f"{settings.API_V1_STR}/orders/", json=order_data)
    
    assert response.status_code == 201
    data = response.json()
    assert data["total_amount"] == "3000.00"
    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 3

    # 4. Verify Stock Reduction
    product_res = client.get(f"{settings.API_V1_STR}/products/{product_id}")
    assert product_res.json()["stock_quantity"] == 7

def test_insufficient_stock_failure():
    # 1. Create Customer
    customer_res = client.post(f"{settings.API_V1_STR}/customers/", json={"name": "Bob", "email": "bob@example.com"})
    customer_id = customer_res.json()["id"]

    # 2. Create Product
    product_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "Phone", "sku": "PHN001", "price": "500.00", "stock_quantity": 2})
    product_id = product_res.json()["id"]

    # 3. Create Order with more than available stock
    order_data = {
        "customer_id": customer_id,
        "items": [
            {"product_id": product_id, "quantity": 5}
        ]
    }
    response = client.post(f"{settings.API_V1_STR}/orders/", json=order_data)
    
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]

    # 4. Verify Stock was NOT reduced
    product_res = client.get(f"{settings.API_V1_STR}/products/{product_id}")
    assert product_res.json()["stock_quantity"] == 2

def test_transaction_rollback():
    # 1. Create Customer
    customer_res = client.post(f"{settings.API_V1_STR}/customers/", json={"name": "Charlie", "email": "charlie@example.com"})
    customer_id = customer_res.json()["id"]

    # 2. Create Products
    p1_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "P1", "sku": "P1", "price": "100.00", "stock_quantity": 10})
    p2_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "P2", "sku": "P2", "price": "100.00", "stock_quantity": 5})
    p1_id = p1_res.json()["id"]
    p2_id = p2_res.json()["id"]

    # 3. Create Order where second item fails (insufficient stock)
    order_data = {
        "customer_id": customer_id,
        "items": [
            {"product_id": p1_id, "quantity": 3},
            {"product_id": p2_id, "quantity": 10} # Fails
        ]
    }
    response = client.post(f"{settings.API_V1_STR}/orders/", json=order_data)
    assert response.status_code == 400

    # 4. Verify P1 stock was NOT reduced (rollback check)
    p1_verify = client.get(f"{settings.API_V1_STR}/products/{p1_id}")
    assert p1_verify.json()["stock_quantity"] == 10

def test_total_amount_calculation():
    # 1. Create Customer
    customer_res = client.post(f"{settings.API_V1_STR}/customers/", json={"name": "Dave", "email": "dave@example.com"})
    customer_id = customer_res.json()["id"]

    # 2. Create Products
    p1_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "A", "sku": "A", "price": "10.00", "stock_quantity": 100})
    p2_res = client.post(f"{settings.API_V1_STR}/products/", json={"name": "B", "sku": "B", "price": "20.00", "stock_quantity": 100})
    p1_id = p1_res.json()["id"]
    p2_id = p2_res.json()["id"]

    # 3. Create Order
    order_data = {
        "customer_id": customer_id,
        "items": [
            {"product_id": p1_id, "quantity": 2}, # 20.00
            {"product_id": p2_id, "quantity": 3}  # 60.00
        ]
    }
    response = client.post(f"{settings.API_V1_STR}/orders/", json=order_data)
    assert response.status_code == 201
    assert response.json()["total_amount"] == "80.00"
