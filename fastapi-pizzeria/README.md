# FastAPI Pizzeria

A FastAPI-based online pizzeria simulator featuring an interactive HTML menu, order management, real-time cooking status via SSE, delivery tracking via SSE, and a WebSocket-powered customer support chatbot.

## Features

- **Interactive menu** — HTML page with one-click ordering
- **Order management** — REST endpoint to place orders with customer details
- **Cooking status** — SSE streaming endpoint that simulates cooking progress
- **Delivery tracking** — SSE endpoint streaming courier location updates
- **WebSocket support** — real-time chat bot answering order-related questions
- **Fully in-memory** — no database required; all state resets on restart

## Tech Stack

- Python 3.11+
- FastAPI
- Server-Sent Events (SSE)
- WebSockets
- Uvicorn

## Project Structure

```
fastapi-pizzeria/
├── app.py              # FastAPI app with all routes + WebSocket handler
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://localhost:8000/menu` in a browser.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/menu` | HTML menu page with order buttons |
| POST | `/order` | Create a new order |
| GET | `/cooking/{order_id}` | SSE stream of cooking status |
| GET | `/track/{order_id}` | SSE stream of delivery tracking |
| WebSocket | `/support` | Real-time support chat |

## Notes

- All data is stored in an in-memory dictionary (lost on restart)
- The HTML menu page includes a JavaScript snippet that auto-generates order URLs
- API docs available at `/docs`
