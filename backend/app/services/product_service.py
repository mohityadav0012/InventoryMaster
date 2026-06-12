from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from uuid import UUID

class ProductService:
    @staticmethod
    def get_all(db: Session):
        return db.scalars(select(Product)).all()

    @staticmethod
    def get_by_id(db: Session, product_id: UUID):
        product = db.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

    @staticmethod
    def create(db: Session, product_in: ProductCreate):
        existing_product = db.scalar(select(Product).where(Product.sku == product_in.sku))
        if existing_product:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Product with SKU {product_in.sku} already exists"
            )
        
        db_product = Product(**product_in.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def update(db: Session, product_id: UUID, product_in: ProductUpdate):
        db_product = ProductService.get_by_id(db, product_id)
        
        update_data = product_in.model_dump(exclude_unset=True)
        
        if "sku" in update_data:
            existing_product = db.scalar(
                select(Product).where(Product.sku == update_data["sku"], Product.id != product_id)
            )
            if existing_product:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Product with SKU {update_data['sku']} already exists"
                )
        
        for field, value in update_data.items():
            setattr(db_product, field, value)
        
        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def delete(db: Session, product_id: UUID):
        db_product = ProductService.get_by_id(db, product_id)
        db.delete(db_product)
        db.commit()
        return {"message": "Product deleted successfully"}
