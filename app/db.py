from pathlib import Path
import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('income','expense','transfer','refund')),
 amount REAL NOT NULL CHECK(amount > 0), category TEXT NOT NULL,
 note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS grades (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 subject TEXT NOT NULL, grade REAL NOT NULL, note TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS tasks (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS wishes (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 title TEXT NOT NULL, target_amount REAL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS deposits (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 bank TEXT NOT NULL, principal REAL NOT NULL, annual_rate REAL NOT NULL,
 term_months INTEGER NOT NULL, opened_on TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pending_finance (
 user_id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('income','expense','transfer','refund')),
 amount REAL NOT NULL CHECK(amount > 0), category TEXT NOT NULL, note TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS purchases (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 title TEXT NOT NULL, price REAL, notes TEXT NOT NULL DEFAULT '',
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
        await db.execute("INSERT INTO transactions(user_id,kind,amount,category,note) VALUES(?,?,?,?,?)",
                         (user_id, kind, amount, category, note))
        await db.commit()

async def finance_summary(path: str, user_id: int) -> tuple[float, float, float]:
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT kind, COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? GROUP BY kind", (user_id,))
        rows = await cur.fetchall()
    totals = {kind: float(amount) for kind, amount in rows}
    return totals.get("income", 0.0), totals.get("refund", 0.0), totals.get("expense", 0.0)

async def add_task(path: str, user_id: int, title: str) -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute("INSERT INTO tasks(user_id,title) VALUES(?,?)", (user_id, title))
        await db.commit()

async def list_tasks(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT id,title,done FROM tasks WHERE user_id=? ORDER BY id DESC LIMIT 20", (user_id,))
        return await cur.fetchall()

async def complete_task(path: str, user_id: int, task_id: int) -> bool:
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("UPDATE tasks SET done=1 WHERE id=? AND user_id=?", (task_id,user_id))
        await db.commit()
        return cur.rowcount > 0

async def add_wish(path: str, user_id: int, title: str, target_amount: float | None) -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute("INSERT INTO wishes(user_id,title,target_amount) VALUES(?,?,?)", (user_id,title,target_amount))
        await db.commit()

async def list_wishes(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT title,target_amount FROM wishes WHERE user_id=? ORDER BY id DESC LIMIT 20", (user_id,))
        return await cur.fetchall()

async def add_grade(path: str, user_id: int, subject: str, grade: float, note: str = "") -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute("INSERT INTO grades(user_id,subject,grade,note) VALUES(?,?,?,?)", (user_id,subject,grade,note))
        await db.commit()

async def list_grades(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT subject,grade,created_at FROM grades WHERE user_id=? ORDER BY id DESC LIMIT 30", (user_id,))
        return await cur.fetchall()

async def grade_averages(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT subject,AVG(grade),COUNT(*) FROM grades WHERE user_id=? GROUP BY subject ORDER BY subject", (user_id,))
        return await cur.fetchall()

async def add_deposit(path: str, user_id: int, bank: str, principal: float, rate: float, months: int) -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute("INSERT INTO deposits(user_id,bank,principal,annual_rate,term_months) VALUES(?,?,?,?,?)",
                         (user_id,bank,principal,rate,months))
        await db.commit()

async def list_deposits(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute("SELECT bank,principal,annual_rate,term_months FROM deposits WHERE user_id=? ORDER BY id DESC", (user_id,))
        return await cur.fetchall()


async def save_pending_finance(path: str, user_id: int, kind: str, amount: float, category: str, note: str) -> None:
    if kind not in {"income", "expense", "transfer", "refund"} or amount <= 0:
        raise ValueError("Invalid pending finance record")
    async with aiosqlite.connect(path) as db:
        await db.execute(
            """INSERT INTO pending_finance(user_id,kind,amount,category,note,created_at)
               VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
               ON CONFLICT(user_id) DO UPDATE SET
                 kind=excluded.kind, amount=excluded.amount, category=excluded.category,
                 note=excluded.note, created_at=CURRENT_TIMESTAMP""",
            (user_id, kind, amount, category, note),
        )
        await db.commit()


async def confirm_pending_finance(path: str, user_id: int) -> tuple[str, float, str, str] | None:
    async with aiosqlite.connect(path) as db:
        await db.execute("BEGIN IMMEDIATE")
        cur = await db.execute(
            """SELECT kind,amount,category,note FROM pending_finance
               WHERE user_id=? AND created_at >= datetime('now','-24 hours')""",
            (user_id,),
        )
        row = await cur.fetchone()
        if row is None:
            await db.execute("DELETE FROM pending_finance WHERE user_id=?", (user_id,))
            await db.commit()
            return None
        await db.execute(
            "INSERT INTO transactions(user_id,kind,amount,category,note) VALUES(?,?,?,?,?)",
            (user_id, row[0], row[1], row[2], row[3]),
        )
        await db.execute("DELETE FROM pending_finance WHERE user_id=?", (user_id,))
        await db.commit()
        return row[0], float(row[1]), row[2], row[3]


async def cancel_pending_finance(path: str, user_id: int) -> None:
    async with aiosqlite.connect(path) as db:
        await db.execute("DELETE FROM pending_finance WHERE user_id=?", (user_id,))
        await db.commit()


async def add_purchase(path: str, user_id: int, title: str, price: float | None = None, notes: str = "") -> None:
    if not title.strip() or (price is not None and price < 0):
        raise ValueError("Invalid purchase")
    async with aiosqlite.connect(path) as db:
        await db.execute(
            "INSERT INTO purchases(user_id,title,price,notes) VALUES(?,?,?,?)",
            (user_id, title.strip(), price, notes),
        )
        await db.commit()


async def list_purchases(path: str, user_id: int):
    async with aiosqlite.connect(path) as db:
        cur = await db.execute(
            "SELECT title,price,notes,created_at FROM purchases WHERE user_id=? ORDER BY id DESC LIMIT 20",
            (user_id,),
        )
        return await cur.fetchall()
