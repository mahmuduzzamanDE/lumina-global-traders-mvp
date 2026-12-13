# Lumina Global Traders

Initial full-stack e-commerce MVP for Germany (DE) and Bangladesh (BD).

## Stack
- Frontend: Next.js App Router, TypeScript, basic responsive CSS
- Backend: FastAPI, SQLAlchemy 2, Pydantic
- Database: PostgreSQL
- Local development: Docker Compose

## Run locally
1. Install Docker Desktop / Docker Engine and Docker Compose.
2. From this directory run: `docker compose up --build`
3. Frontend: http://localhost:3000
4. Backend API docs: http://localhost:8000/docs
5. Health check: http://localhost:8000/health

The initial implementation uses sample catalogue data. It does not accept payments or create real orders yet. Do not use it for commercial transactions until legal, tax, payment, security, privacy, shipping and product-compliance requirements have been reviewed.

## Project structure
- `frontend/`: storefront with market selector, product listing and cart
- `backend/`: FastAPI API and SQLAlchemy models
- `docker-compose.yml`: local services

## Useful API routes
- `GET /health`
- `GET /api/v1/markets`
- `GET /api/v1/products?market=DE`
- `GET /api/v1/products/{product_id}?market=BD`
