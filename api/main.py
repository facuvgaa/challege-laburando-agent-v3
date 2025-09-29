from typing import Optional
from fastapi import FastAPI ,HTTPException, Query, Path
from . import queries
from . import models

app = FastAPI()




@app.get("/products")
def list_products(q: Optional[str] = None):
    try:
        products = queries.get_product(q)
        return {"status": "success", "data": products}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    

@app.get("/products/{product_id}")
def product_detail(product_id: str = Path(...)):
    product = queries.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product

#carritos

@app.post("/carts", status_code=201)
def api_create_cart(cart: models.CartCreate):
    try:
        cart_id = queries.create_cart([item.model_dump() for item in cart.items])
        return {"status": "success", "data": cart_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/carts/{cart_id}")
def api_update_cart(cart_id: int, cart: models.CartUpdate):
    try:
        result = queries.update_cart(cart_id, [item.model_dump() for item in cart.items])
        if result is None:
            return {"status": "success", "message": "Carrito eliminado porque quedó vacío", "data": None}
        return {"status": "success", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#apis fuera del desafio

@app.get("/carts/{cart_id}")
def api_get_cart(cart_id: int):
    items = queries.get_cart_items(cart_id)
    if items is None:
        raise HTTPException(status_code=404, detail="Carrito no encontrado")
    return {"status": "success", "data": items}

@app.delete("/carts/{cart_id}")
def api_delete_cart(cart_id: int):
    try:
        queries.delete_cart(cart_id)
        return {"status": "success", "message": f"Carrito {cart_id} eliminado correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

