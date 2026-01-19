
# Backend (FastAPI)

A simple e-commerce backend exposing cart, checkout, payment, and order endpoints.

## Run

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Environment

- `BACKEND_HOST` (default: `0.0.0.0`)
- `BACKEND_PORT` (default: `8000`)
- `BACKEND_LOG_LEVEL` (default: `INFO`)
- `BACKEND_ALLOWED_ORIGINS` (default: `*`)

## Endpoints

- `GET /health`
- `GET /api/cart`
- `POST /api/cart/items` — body: `{ sku, name, price, quantity }`
- `DELETE /api/cart`
- `POST /api/cart/apply-coupon` — body: `{ code }` — coupons: `SAVE10`, `SAVE20`, `FREESHIP`
- `POST /api/checkout`
- `POST /api/payment` — body: `{ cardholder, card_last4, exp_month, exp_year, cvv }`
- `POST /api/order`

## Notes

- In-memory store for demo only.
- Logging to console and `backend/app/backend.log`.
