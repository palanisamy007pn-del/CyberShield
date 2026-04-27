import aiosqlite
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "ids_data.db")
DB_PATH = os.path.abspath(DB_PATH)


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL,
                severity TEXT NOT NULL,
                source_ip TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour TEXT NOT NULL,
                attack_type TEXT NOT NULL,
                count INTEGER DEFAULT 1
            )
        """)
        await db.commit()


async def insert_detection(timestamp: str, prediction: str, confidence: float, severity: str, source_ip: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO detections (timestamp, prediction, confidence, severity, source_ip) VALUES (?, ?, ?, ?, ?)",
            (timestamp, prediction, confidence, severity, source_ip)
        )
        await db.commit()


async def get_logs(limit: int = 100, offset: int = 0):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM detections ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        async with db.execute("SELECT COUNT(*) as total FROM detections") as cur:
            total = (await cur.fetchone())["total"]

        async with db.execute(
            "SELECT COUNT(*) as threats FROM detections WHERE prediction != 'Normal'"
        ) as cur:
            threats = (await cur.fetchone())["threats"]

        async with db.execute(
            "SELECT prediction, COUNT(*) as count FROM detections GROUP BY prediction ORDER BY count DESC"
        ) as cur:
            distribution = [dict(r) for r in await cur.fetchall()]

        async with db.execute(
            "SELECT * FROM detections ORDER BY id DESC LIMIT 10"
        ) as cur:
            recent = [dict(r) for r in await cur.fetchall()]

        return {
            "total": total,
            "threats": threats,
            "safe": total - threats,
            "threat_ratio": round((threats / total * 100), 2) if total > 0 else 0,
            "distribution": distribution,
            "recent": recent,
        }


async def get_analytics():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT strftime('%H:%M', timestamp) as minute,
                   COALESCE(SUM(CASE WHEN prediction != 'Normal' THEN 1 ELSE 0 END), 0) as attacks,
                   COALESCE(SUM(CASE WHEN prediction = 'Normal' THEN 1 ELSE 0 END), 0) as safe,
                   COUNT(*) as total
            FROM detections
            GROUP BY minute
            ORDER BY minute DESC
            LIMIT 30
            """
        ) as cur:
            timeline = [dict(r) for r in await cur.fetchall()]

        async with db.execute(
            "SELECT prediction, COUNT(*) as count FROM detections GROUP BY prediction"
        ) as cur:
            distribution = [dict(r) for r in await cur.fetchall()]

        return {"timeline": list(reversed(timeline)), "distribution": distribution}


async def clear_logs():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM detections")
        await db.execute("DELETE FROM stats")
        await db.commit()
