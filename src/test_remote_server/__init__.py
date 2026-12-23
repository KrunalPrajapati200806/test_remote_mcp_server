# # http://localhost:6274/?MCP_PROXY_AUTH_TOKEN=027f4f87709cf9fee95b50dcb9d27c7d9892ec4e46f25b174a3c00adfcbff832
# # from fastmcp import FastMCP
# # import random
# # import json
# # mcp=FastMCP(name="Simple Calculator Server")

# # @mcp.tool
# # def add(a:int,b:int)->int:
# #     """
# #     Add two numbers together.
    
# #     Args:
# #         a:First Number
# #         b:Second Numer
    
# #     Returns:
# #         The sum of the a and b
# #     """
# #     return a+b

# # @mcp.tool
# # def random_number(min:int=1,max:int=100)->int:
# #     """
# #     Generate a random number between min and max.
    
# #     Args:
# #         min: Minimum value
# #         max: Maximum value
    
# #     Returns:
# #         A random integer between min and max.
# #     """
# #     return random.randint(min,max)

# """Expense tracker MCP server backed by SQLite."""
# import sqlite3
# from contextlib import closing
# from datetime import date as Date
# from pathlib import Path

# from fastmcp import FastMCP

# # Absolute path: Claude Desktop does not start the server in your project folder
# # DB_PATH = Path.home() / "expense_tracker.db"
# DB_PATH = Path(__file__).resolve().parents[2] / "expense_tracker.db"

# mcp = FastMCP("Expense Tracker")


# def query(sql: str, params: tuple = ()) -> tuple[list[dict], int, int]:
#     """Run one statement and return (rows, last row id, rows changed)."""
#     with closing(sqlite3.connect(DB_PATH)) as conn:
#         conn.row_factory = sqlite3.Row
#         with conn:  # commits, or rolls back on error
#             cur = conn.execute(sql, params)
#             return [dict(r) for r in cur.fetchall()], cur.lastrowid, cur.rowcount


# query("""
#     CREATE TABLE IF NOT EXISTS transactions (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         type TEXT NOT NULL CHECK (type IN ('expense', 'credit')),
#         date TEXT NOT NULL,
#         amount REAL NOT NULL CHECK (amount > 0),
#         category TEXT NOT NULL,
#         note TEXT NOT NULL DEFAULT ''
#     )
# """)


# def clean_date(value: str) -> str:
#     """Return a YYYY-MM-DD date, using today if empty."""
#     return Date.fromisoformat(value).isoformat() if value else Date.today().isoformat()


# def date_filter(start_date: str, end_date: str) -> tuple[str, list]:
#     sql, params = "", []
#     if start_date:
#         sql += " AND date >= ?"
#         params.append(clean_date(start_date))
#     if end_date:
#         sql += " AND date <= ?"
#         params.append(clean_date(end_date))
#     return sql, params


# def insert(kind: str, amount: float, category: str, date: str, note: str) -> dict:
#     if amount <= 0:
#         raise ValueError("Amount must be greater than 0")
#     _, new_id, _ = query(
#         "INSERT INTO transactions (type, date, amount, category, note) VALUES (?, ?, ?, ?, ?)",
#         (kind, clean_date(date), round(amount, 2), category.strip().lower(), note),
#     )
#     return {"status": "added", "id": new_id}


# @mcp.tool
# def add_expense(amount: float, category: str, date: str = "", note: str = "") -> dict:
#     """Add an expense. date is YYYY-MM-DD (default: today)."""
#     return insert("expense", amount, category, date, note)


# @mcp.tool
# def list_expenses(start_date: str = "", end_date: str = "") -> list[dict]:
#     """List expenses, optionally between two YYYY-MM-DD dates (inclusive)."""
#     where, params = date_filter(start_date, end_date)
#     rows, _, _ = query(
#         "SELECT id, date, amount, category, note FROM transactions "
#         f"WHERE type = 'expense'{where} ORDER BY date, id",
#         tuple(params),
#     )
#     return rows


# @mcp.tool
# def summarize(start_date: str = "", end_date: str = "") -> dict:
#     """Total expenses by category, plus total credit and balance, for a date range."""
#     where, params = date_filter(start_date, end_date)
#     rows, _, _ = query(
#         "SELECT type, category, ROUND(SUM(amount), 2) AS total, COUNT(*) AS count "
#         f"FROM transactions WHERE 1 = 1{where} GROUP BY type, category ORDER BY total DESC",
#         tuple(params),
#     )
#     spent = round(sum(r["total"] for r in rows if r["type"] == "expense"), 2)
#     credited = round(sum(r["total"] for r in rows if r["type"] == "credit"), 2)
#     return {
#         "expenses_by_category": [
#             {k: r[k] for k in ("category", "total", "count")}
#             for r in rows if r["type"] == "expense"
#         ],
#         "total_expense": spent,
#         "total_credit": credited,
#         "balance": round(credited - spent, 2),
#     }


# @mcp.tool
# def edit_expense(
#     expense_id: int,
#     amount: float | None = None,
#     category: str | None = None,
#     date: str | None = None,
#     note: str | None = None,
# ) -> dict:
#     """Edit an expense by id. Only the fields you pass are changed."""
#     if amount is not None and amount <= 0:
#         raise ValueError("Amount must be greater than 0")
#     changes = {}
#     if amount is not None:
#         changes["amount"] = round(amount, 2)
#     if category is not None:
#         changes["category"] = category.strip().lower()
#     if date:
#         changes["date"] = clean_date(date)
#     if note is not None: 
#         changes["note"] = note
#     if not changes:
#         return {"status": "nothing to change"}
#     assignments = ", ".join(f"{col} = ?" for col in changes)  # fixed column names only
#     _, _, count = query(
#         f"UPDATE transactions SET {assignments} WHERE id = ? AND type = 'expense'",
#         (*changes.values(), expense_id),
#     )
#     return {"status": "updated" if count else "not found", "id": expense_id}


# @mcp.tool
# def delete_expense(expense_id: int) -> dict:
#     """Delete an expense by id."""
#     _, _, count = query(
#         "DELETE FROM transactions WHERE id = ? AND type = 'expense'", (expense_id,)
#     )
#     return {"status": "deleted" if count else "not found", "id": expense_id}


# @mcp.tool
# def credit(amount: float, source: str, date: str = "", note: str = "") -> dict:
#     """Record money received (salary, refund, etc.). date is YYYY-MM-DD."""
#     return insert("credit", amount, source, date, note)


# # def main() -> None:
# #     mcp.run()


# # if __name__ == "__main__":
# #     main()

# if __name__=="__main__":
#     #This is for STDIO
#         #mcp.run()
#     #This is for HTTP
#     mcp.run(transport="http",host="0.0.0.0",port=8000)





"""Expense tracker MCP server backed by SQLite (async)."""
import os
import tempfile
from contextlib import asynccontextmanager
from datetime import date as Date
from pathlib import Path

import aiosqlite
from fastmcp import FastMCP

# Cloud hosts often block writes to the code folder, so default to the temp folder.
# Set the DB_PATH environment variable to choose another location.
DB_PATH = Path(os.getenv("DB_PATH") or Path(tempfile.gettempdir()) / "expense_tracker.db")


async def query(sql: str, params: tuple = ()) -> tuple[list[dict], int, int]:
    """Run one statement and return (rows, last row id, rows changed)."""
    # Closing without a commit discards the changes, so errors roll back
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(sql, params) as cur:
            rows = [dict(r) for r in await cur.fetchall()]
            last_id, changed = cur.lastrowid, cur.rowcount
        await conn.commit()
        return rows, last_id, changed


async def init_db() -> None:
    await query("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK (type IN ('expense', 'credit')),
            date TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            category TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        )
    """)


@asynccontextmanager
async def lifespan(server: FastMCP):
    """Create the table when the server starts."""
    await init_db()
    yield


mcp = FastMCP("Expense Tracker", lifespan=lifespan)


def clean_date(value: str) -> str:
    """Return a YYYY-MM-DD date, using today if empty."""
    return Date.fromisoformat(value).isoformat() if value else Date.today().isoformat()


def date_filter(start_date: str, end_date: str) -> tuple[str, list]:
    sql, params = "", []
    if start_date:
        sql += " AND date >= ?"
        params.append(clean_date(start_date))
    if end_date:
        sql += " AND date <= ?"
        params.append(clean_date(end_date))
    return sql, params


async def insert(kind: str, amount: float, category: str, date: str, note: str) -> dict:
    if amount <= 0:
        raise ValueError("Amount must be greater than 0")
    _, new_id, _ = await query(
        "INSERT INTO transactions (type, date, amount, category, note) VALUES (?, ?, ?, ?, ?)",
        (kind, clean_date(date), round(amount, 2), category.strip().lower(), note),
    )
    return {"status": "added", "id": new_id}


@mcp.tool
async def add_expense(amount: float, category: str, date: str = "", note: str = "") -> dict:
    """Add an expense. date is YYYY-MM-DD (default: today)."""
    return await insert("expense", amount, category, date, note)


@mcp.tool
async def list_expenses(start_date: str = "", end_date: str = "") -> list[dict]:
    """List expenses, optionally between two YYYY-MM-DD dates (inclusive)."""
    where, params = date_filter(start_date, end_date)
    rows, _, _ = await query(
        "SELECT id, date, amount, category, note FROM transactions "
        f"WHERE type = 'expense'{where} ORDER BY date, id",
        tuple(params),
    )
    return rows


@mcp.tool
async def summarize(start_date: str = "", end_date: str = "") -> dict:
    """Total expenses by category, plus total credit and balance, for a date range."""
    where, params = date_filter(start_date, end_date)
    rows, _, _ = await query(
        "SELECT type, category, ROUND(SUM(amount), 2) AS total, COUNT(*) AS count "
        f"FROM transactions WHERE 1 = 1{where} GROUP BY type, category ORDER BY total DESC",
        tuple(params),
    )
    spent = round(sum(r["total"] for r in rows if r["type"] == "expense"), 2)
    credited = round(sum(r["total"] for r in rows if r["type"] == "credit"), 2)
    return {
        "expenses_by_category": [
            {k: r[k] for k in ("category", "total", "count")}
            for r in rows if r["type"] == "expense"
        ],
        "total_expense": spent,
        "total_credit": credited,
        "balance": round(credited - spent, 2),
    }


@mcp.tool
async def edit_expense(
    expense_id: int,
    amount: float | None = None,
    category: str | None = None,
    date: str | None = None,
    note: str | None = None,
) -> dict:
    """Edit an expense by id. Only the fields you pass are changed."""
    if amount is not None and amount <= 0:
        raise ValueError("Amount must be greater than 0")
    changes = {}
    if amount is not None:
        changes["amount"] = round(amount, 2)
    if category is not None:
        changes["category"] = category.strip().lower()
    if date:
        changes["date"] = clean_date(date)
    if note is not None:
        changes["note"] = note
    if not changes:
        return {"status": "nothing to change"}
    assignments = ", ".join(f"{col} = ?" for col in changes)  # fixed column names only
    _, _, count = await query(
        f"UPDATE transactions SET {assignments} WHERE id = ? AND type = 'expense'",
        (*changes.values(), expense_id),
    )
    return {"status": "updated" if count else "not found", "id": expense_id}


@mcp.tool
async def delete_expense(expense_id: int) -> dict:
    """Delete an expense by id."""
    _, _, count = await query(
        "DELETE FROM transactions WHERE id = ? AND type = 'expense'", (expense_id,)
    )
    return {"status": "deleted" if count else "not found", "id": expense_id}


@mcp.tool
async def credit(amount: float, source: str, date: str = "", note: str = "") -> dict:
    """Record money received (salary, refund, etc.). date is YYYY-MM-DD."""
    return await insert("credit", amount, source, date, note)


if __name__ == "__main__":
    # For STDIO use: mcp.run()
    mcp.run(transport="http", host="0.0.0.0", port=8000)