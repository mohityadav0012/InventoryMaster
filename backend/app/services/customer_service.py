from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate
from uuid import UUID

class CustomerService:
    @staticmethod
    def get_all(db: Session):
        return db.scalars(select(Customer)).all()

    @staticmethod
    def get_by_id(db: Session, customer_id: UUID):
        customer = db.get(Customer, customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer

    @staticmethod
    def create(db: Session, customer_in: CustomerCreate):
        existing_customer = db.scalar(select(Customer).where(Customer.email == customer_in.email))
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Customer with email {customer_in.email} already exists"
            )
        
        db_customer = Customer(**customer_in.model_dump())
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        return db_customer

    @staticmethod
    def update(db: Session, customer_id: UUID, customer_in: CustomerUpdate):
        db_customer = CustomerService.get_by_id(db, customer_id)
        
        update_data = customer_in.model_dump(exclude_unset=True)
        
        if "email" in update_data:
            existing_customer = db.scalar(
                select(Customer).where(Customer.email == update_data["email"], Customer.id != customer_id)
            )
            if existing_customer:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Customer with email {update_data['email']} already exists"
                )
        
        for field, value in update_data.items():
            setattr(db_customer, field, value)
        
        db.commit()
        db.refresh(db_customer)
        return db_customer

    @staticmethod
    def delete(db: Session, customer_id: UUID):
        db_customer = CustomerService.get_by_id(db, customer_id)
        db.delete(db_customer)
        db.commit()
        return {"message": "Customer deleted successfully"}
