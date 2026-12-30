from pathlib import Path
import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('income','expense','transfer','refund')),
 amount REAL NOT NULL CHECK(amount > 0),
 category TEXT NOT NULL,
 note TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS grades (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 subject TEXT NOT NULL,
 grade REAL NOT NULL,
 note TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS tasks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 title TEXT NOT NULL,
 done INTEGER NOT NULL DEFAULT 0,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS wishes (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 title TEXT NOT NULL,
 target_amount REAL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS deposits (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 bank TEXT NOT NULL,
 principal REAL NOT NULL,
 annual_rate REAL NOT NULL,
 term_months INTEGER NOT NULL,
 opened_on TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS purchases (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL,
 title TEXT NOT NULL,
 price REAL,
 notes TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

async def init_db(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(path) as db:
        await db.executescript(SCHEMA)
        await db.commit()

async def add_transaction(path: str, user_id: int, kind: str, amount: float, category: str, note: str) -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute(
            "INSERT INTO transactions(user_id,kind,amount,category,note) VALUES(?,?,?,?,?)",
            (user_id, kind, amount, category, note),
        )
        await db.commit()

async def finance_summary(path: str, user_id: int) -> tuple[float, float]:
    async with aiosqlite.connect(path) as db:
        cur = await db.execute(
            "SELECT kind, COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? GROUP BY kind",
            (user_id,),
        )
        rows = await cur.fetchall()
    totals = {kind: float(amount) for kind, amount in rows}
    return totals.get("income", 0.0) + totals.get("refund", 0.0), totals.get("expense", 0.0)
