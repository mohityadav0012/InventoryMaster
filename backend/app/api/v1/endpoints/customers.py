from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.services.customer_service import CustomerService
from uuid import UUID
from typing import List

router = APIRouter()

@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(customer_in: CustomerCreate, db: Session = Depends(get_db)):
    return CustomerService.create(db, customer_in)

@router.get("/", response_model=List[CustomerResponse])
def get_customers(db: Session = Depends(get_db)):
    return CustomerService.get_all(db)

@router.get("/{id}", response_model=CustomerResponse)
def get_customer(id: UUID, db: Session = Depends(get_db)):
    return CustomerService.get_by_id(db, id)

@router.put("/{id}", response_model=CustomerResponse)
def update_customer(id: UUID, customer_in: CustomerUpdate, db: Session = Depends(get_db)):
    return CustomerService.update(db, id, customer_in)

@router.delete("/{id}")
def delete_customer(id: UUID, db: Session = Depends(get_db)):
    return CustomerService.delete(db, id)
