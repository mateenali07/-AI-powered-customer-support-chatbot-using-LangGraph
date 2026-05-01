import os
from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Mock E-commerce API")

# Mock Database
ORDERS = {
    "ORD-101": {
        "product": "Blue Shirt",
        "price": 25.0,
        "purchase_date": (datetime.now() - timedelta(days=5)).isoformat(),
        "status": "delivered",
        "return_eligible": True
    },
    "ORD-102": {
        "product": "Denim Jeans",
        "price": 50.0,
        "purchase_date": (datetime.now() - timedelta(days=45)).isoformat(),
        "status": "delivered",
        "return_eligible": False,
        "reason": "Return period (30 days) expired."
    },
    "ORD-103": {
        "product": "Running Shoes",
        "price": 80.0,
        "purchase_date": (datetime.now() - timedelta(days=2)).isoformat(),
        "status": "delivered",
        "return_eligible": True
    }
}

MOCK_API_KEY = os.getenv("MOCK_API_KEY", "secret_api_key_123")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != MOCK_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

class ReturnRequest(BaseModel):
    order_id: str
    reason: str

@app.get("/orders/{order_id}")
async def get_order(order_id: str, api_key: str = Depends(verify_api_key)):
    order = ORDERS.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"order_id": order_id, **order}

@app.post("/returns")
async def process_return(request: ReturnRequest, api_key: str = Depends(verify_api_key)):
    order = ORDERS.get(request.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if not order.get("return_eligible"):
        return {
            "status": "rejected",
            "message": f"Return ineligible: {order.get('reason', 'Unknown reason')}"
        }
    
    return {
        "status": "confirmed",
        "message": f"Return confirmed for {order['product']}. Refund of ${order['price']} simulated.",
        "refund_amount": order["price"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
