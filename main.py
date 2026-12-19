import os

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

DATABASE_URL = os.environ["DATABASE_URL"]


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT DEFAULT 'general'
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


init_db()


class ExpenseIn(BaseModel):
    name: str
    amount: float
    category: str = "general"


@app.get("/expenses")
def get_expenses():
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM expenses ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


@app.post("/expenses", status_code=201)
def add_expense(expense: ExpenseIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (name, amount, category) VALUES (%s, %s, %s) RETURNING id",
        (expense.name, expense.amount, expense.category),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, **expense.model_dump()}


@app.get("/expenses/summary")
def get_expenses_summary():
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(
        "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category ORDER BY category"
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM expenses WHERE id = %s", (expense_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return row


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: ExpenseIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE expenses SET name = %s, amount = %s, category = %s WHERE id = %s",
        (expense.name, expense.amount, expense.category, expense_id),
    )
    updated = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    if updated == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"id": expense_id, **expense.model_dump()}


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
    deleted = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
