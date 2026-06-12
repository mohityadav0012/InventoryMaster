from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.services.product_service import ProductService
from uuid import UUID
from typing import List

router = APIRouter()

@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    return ProductService.create(db, product_in)

@router.get("/", response_model=List[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return ProductService.get_all(db)

@router.get("/{id}", response_model=ProductResponse)
def get_product(id: UUID, db: Session = Depends(get_db)):
    return ProductService.get_by_id(db, id)

@router.put("/{id}", response_model=ProductResponse)
def update_product(id: UUID, product_in: ProductUpdate, db: Session = Depends(get_db)):
    return ProductService.update(db, id, product_in)

@router.delete("/{id}")
def delete_product(id: UUID, db: Session = Depends(get_db)):
    return ProductService.delete(db, id)
