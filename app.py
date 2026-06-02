import asyncio # for concurrent code
import uuid # for generating universally unique identifiers 
import random
from fastapi import FastAPI , HTTPException , BackgroundTasks # utility to schedule a function to run after returning a web response . 
from pydantic import BaseModel , Field

app = FastAPI(title ="Distributed Order System")

# fake database layers : 
ORDER_DATABASE = {}
PROCESSED_IDEMPOTENCY_KEYS = set()

# data contract 
class OrderRequest(BaseModel):
    item_name : str 
    # ... means there is no default value and the user has to provide the data
    quantity : int = Field(... , ge=1 , le=100)
    price : float = Field(... , ge=0)
    idempotency_key : str

# distributed worker simulation 
# asynchronus coroutine the function is allowed to pause itself when it hits a slow operation 
# and let python run other code 
async def send_notification_worker(order_id:str ,item_name:str):
    print(f"[WORKER] processing order {order_id}")
    # simulate latency 
    # await : this step is going to take a moment , feel free to handle other tasks and come back in 0.5 seconds
    await asyncio.sleep(0.5)

    # simulate failure
    if random.random() < 0.3 :
        print(f"[WORKER FAIL] Notification failed for {order_id}")
        return False 
    print(f"[WORKER OK] Sent notification for {item_name}")
    return True
    
    # Create order api 
@app.post("/orders")
async def create_order(order: OrderRequest , background_tasks : BackgroundTasks):
        # 1. Idempotency check : prevents double charging 
    if order.idempotency_key in PROCESSED_IDEMPOTENCY_KEYS :
            raise HTTPException(status_code = 409 , detail = "Duplicate Request Detected")
        # 2. Create order id 
    order_id = str(uuid.uuid4())

        # 3. Store Order
    ORDER_DATABASE[order_id] = {
        "item_name" : order.item_name , 
        "quantity" :order.quantity , 
        "price" : order.price ,
        "status" : "PLACED" 
        }
    
    # mark idempotency key used 
    PROCESSED_IDEMPOTENCY_KEYS.add(order.idempotency_key)

    # Async worker ( non blocking )
    background_tasks.add_task(send_notification_worker , order_id , order.item_name)
    return {"order_id" : order_id ,"status": " accepted " }

# Get order api
@app.get("/orders/{order_id}")
async def get_order(order_id:str):
     if order_id not in ORDER_DATABASE:
          raise HTTPException(status_code = 404 , detail = "Order not found")
     return ORDER_DATABASE[order_id]