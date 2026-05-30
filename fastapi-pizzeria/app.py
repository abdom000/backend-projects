from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse 
from collections.abc import AsyncIterable 
from pydantic import BaseModel
from typing import Optional
import uuid
import time
import json

app = FastAPI()

MENU = [
    {"id": 1, "name": "Margherita", "price": 8},
    {"id": 2, "name": "Pepperoni", "price": 10},
    {"id": 3, "name": "BBQ Chicken", "price": 12},
    {"id": 4, "name": "Veggie", "price": 9}
]

orders = {}

class OrderRequest(BaseModel):
    item_id: int
    customer_name: Optional[str] = "Unknown"
    address: Optional[str] = "Unknown"

@app.get("/menu", response_class=HTMLResponse)
async def get_menu():
    items_html = ""
    for item in MENU:
        items_html += f"""
        <div style="border:1px solid #ccc; padding:12px; margin-bottom:10px; border-radius:8px;">
            <strong>{item['name']}</strong><br>
            Price: ${item['price']}<br><br>
            <button onclick="placeOrder({item['id']})">Order</button>
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Online Pizzeria</title>
        <meta charset="UTF-8">
    </head>
    <body style="font-family: Arial; max-width: 700px; margin: 40px auto;">
        <h1>Online Pizzeria</h1>
        <h2>Menu</h2>
        {items_html}
        <pre id="result">No order yet.</pre>

        <script>
            async function placeOrder(itemId) {{
                const response = await fetch('/order', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{
                        item_id: itemId,
                        customer_name: "Ali",
                        address: "Cairo"
                    }})
                }});

                const data = await response.json();

                document.getElementById('result').textContent =
                    "Order created!\\n" +
                    "Order ID: " + data.order_id + "\\n\\n" +
                    "Cooking: /cooking/" + data.order_id + "\\n" +
                    "Tracking: /track/" + data.order_id + "\\n" +
                    "Docs: /docs";
            }}
        </script>
    </body>
    </html>
    """
    return html

@app.post("/order")
async def create_order(order: OrderRequest):
    item = next((x for x in MENU if x["id"] == order.item_id), None)
    if not item:
        raise HTTPException(status_code=400, detail="Invalid item_id")

    order_id = str(uuid.uuid4())
    orders[order_id] = {
        "item": item,
        "customer_name": order.customer_name,
        "address": order.address,
        "status": "received"
    }

    return {
        "message": "Order accepted",
        "order_id": order_id
    }

@app.get("/cooking/{order_id}")
async def cooking(order_id: str):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")

    def generate():
        steps = ["30s\n", "15s\n", "5s\n", "all done!\n"]
        for step in steps:
            yield step
            time.sleep(2)
        orders[order_id]["status"] = "cooked"

    return StreamingResponse(generate(), media_type="text/plain")

import asyncio
from fastapi.sse import EventSourceResponse

@app.get("/track/{order_id}")
async def track(order_id: str, response_class=EventSourceResponse) -> AsyncIterable[str]:
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")

    # def event_stream(): 
    locations = [
        {"x": 1, "y": 1, "message": "Courier started"},
        {"x": 2, "y": 3, "message": "Courier is moving"},
        {"x": 4, "y": 5, "message": "Courier is near you"},
        {"x": 6, "y": 7, "message": "Delivered"}
    ]

    for loc in locations:
        await asyncio.sleep(2)
        yield f"data: {json.dumps(loc)}\n\n"

        # orders[order_id]["status"] = "delivered"

    # return StreamingResponse(event_stream(), media_type="text/event-stream")

@app.websocket("/support")
async def support(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_text()
            text = message.lower().strip()

            if "where is my order" in text:
                await websocket.send_text("on its way!")
            elif "thanks" in text:
                await websocket.send_text("enjoy your meal!")
            else:
                await websocket.send_text("support bot: please ask about your order.")
    except WebSocketDisconnect:
        pass