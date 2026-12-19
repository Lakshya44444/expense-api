# Expense API

A simple REST API to track expenses, built with FastAPI and SQLite.

## Setup
pip install fastapi uvicorn

## Run
uvicorn main:app --reload

## Endpoints
- GET /expenses
- POST /expenses
- GET /expenses/{id}
- PUT /expenses/{id}
- DELETE /expenses/{id}