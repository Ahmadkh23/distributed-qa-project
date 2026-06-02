import pytest 
import uuid
from fastapi.testclient import TestClient
from app import app ,  ORDER_DATABASE , PROCESSED_IDEMPOTENCY_KEYS

client = TestClient(app)

# reset state before every test : 
@pytest.fixture(autouse = True)
def clear_state():
    ORDER_DATABASE.clear()
    PROCESSED_IDEMPOTENCY_KEYS.clear()

# 1. happy bath test 
def test_create_order():
    payload = {
        "item_name"  : "mouse" ,
        "quantity" : 2 , 
        "price" : 10.0 ,
        "idempotency_key" : str(uuid.uuid4())
    }
    res = client.post("/orders" , json = payload)

    assert res.status_code == 200
    assert "order_id" in res.json()

# Boundary Testing : 
def test_quantity_boundaries():
    low = {"item_name" : "A" , "quantity" : 1 , "price" : 1 , "idempotency_key" : str(uuid.uuid4())}
    high = {"item_name" : "B" , "quantity" : 10 , "price" : 1 , "idempotency_key" : str(uuid.uuid4())}
    invalid = {"item_name" : "C" , "quantity" : 0 , "price" : 1 , "idempotency_key" : str(uuid.uuid4())}

    assert client.post("/orders" , json=low).status_code == 200
    assert client.post("/orders" , json=high).status_code == 200
    assert client.post("/orders" , json=invalid).status_code == 422

# Idempotency Test : 
def test_idempotency():
    key = "same-key"
    payload = {
        "item_name" : "GPU" , 
        "quantity" : 1 , 
        "price" : 10 , 
        "idempotency_key" : key
    }

    r1 = client.post("/orders" , json= payload )
    r2 = client.post("/orders" , json = payload )

    assert r1.status_code == 200
    assert r2.status_code == 409

# Get Order Test : 
def test_get_order():
     
     payload = {
        "item_name" : "Keyboard" , 
        "quantity" : 1 , 
        "price" : 50 , 
        "idempotency_key" : str(uuid.uuid4())
    }
     # placing the fake order
     r = client.post("/orders" , json = payload )
     # reading the recipt
     order_id = r.json()["order_id"]
     # Checking the status of the order
     get = client.get(f"/orders/{order_id}")

     assert get.status_code == 200
     assert get.json()["item_name"] == "Keyboard"

