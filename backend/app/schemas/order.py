from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import List

class OrderItemBase(BaseModel):
    product_id: UUID
    quantity: int = Field(gt=0)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: UUID
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)

class OrderCreate(BaseModel):
    customer_id: UUID
    items: List[OrderItemCreate] = Field(min_length=1)

class OrderResponse(BaseModel):
    id: UUID
    customer_id: UUID
    order_date: datetime
    total_amount: Decimal
    items: List[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
