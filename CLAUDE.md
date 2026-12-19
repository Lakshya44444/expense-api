# Expense API
- FastAPI + PostgreSQL (psycopg2), deployed on Render
- Use %s placeholders, never f-strings in SQL
- DATABASE_URL comes from environment variable
- Run: uvicorn main:app --reload
- Test: pytest