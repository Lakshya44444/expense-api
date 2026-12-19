import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
DB_FILE = "expenses.db"

# //new file
def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row   # rows ko dict jaisa banata hai
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT DEFAULT 'general'
        )
    """)
    conn.commit()
    conn.close()


init_db()


class ExpenseIn(BaseModel):
    name: str
    amount: float
    category: str = "general"


@app.get("/expenses")
def get_expenses():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM expenses").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/expenses", status_code=201)
def add_expense(expense: ExpenseIn):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO expenses (name, amount, category) VALUES (?, ?, ?)",
        (expense.name, expense.amount, expense.category),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, **expense.model_dump()}


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return dict(row)


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: ExpenseIn):
    conn = get_conn()
    cur = conn.execute(
        "UPDATE expenses SET name = ?, amount = ?, category = ? WHERE id = ?",
        (expense.name, expense.amount, expense.category, expense_id),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"id": expense_id, **expense.model_dump()}


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    conn = get_conn()
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Expense not found")