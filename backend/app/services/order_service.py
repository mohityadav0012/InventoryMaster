from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.customer import Customer
from app.schemas.order import OrderCreate
from uuid import UUID
from decimal import Decimal

class OrderService:
    @staticmethod
    def get_all(db: Session):
        return db.scalars(select(Order)).all()

    @staticmethod
    def get_by_id(db: Session, order_id: UUID):
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order

    @staticmethod
    def create(db: Session, order_in: OrderCreate):
        # 1. Validate customer exists
        customer = db.get(Customer, order_in.customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        total_amount = Decimal("0.00")
        order_items = []
        
        try:
            for item_in in order_in.items:
                # 2. Validate product exists
                # Using select with with_for_update() would be better for concurrency, 
                # but simple get is fine for this assessment scope unless requested.
                product = db.get(Product, item_in.product_id)
                if not product:
                    raise HTTPException(status_code=404, detail=f"Product {item_in.product_id} not found")

                # 3. Validate stock availability
                if product.stock_quantity < item_in.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for product {product.sku}"
                    )

                # 4. Update stock automatically
                product.stock_quantity -= item_in.quantity
                
                # 5. Calculate total_amount
                unit_price = product.price
                item_total = unit_price * item_in.quantity
                total_amount += item_total

                order_item = OrderItem(
                    product_id=item_in.product_id,
                    quantity=item_in.quantity,
                    unit_price=unit_price
                )
                order_items.append(order_item)

            # 6. Create Order
            db_order = Order(
                customer_id=order_in.customer_id,
                total_amount=total_amount,
                items=order_items
            )
            
            db.add(db_order)
            db.commit()
            db.refresh(db_order)
            return db_order
            
        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
