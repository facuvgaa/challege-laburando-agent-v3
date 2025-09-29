from pydantic import BaseModel
from typing import List

class ProductItem(BaseModel):
    products_id: str
    qty: int

class CartCreate(BaseModel):
    items: List[ProductItem]

class CartUpdate(BaseModel):
    items: List[ProductItem]