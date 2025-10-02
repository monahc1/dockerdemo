import os
from flask import Flask, jsonify
from sqlalchemy import create_engine, text
import redis

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://appuser:apppass@db:5432/appdb")
REDIS_URL = os.environ.get("REDIS_URL", "redis://cache:6379/0")

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=5, max_overflow=10)
r = redis.from_url(REDIS_URL)

@app.get("/")
def index():
    # Test DB: créer table + insérer une ligne
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS hits (id serial primary key, ts timestamptz default now());"))
        conn.execute(text("INSERT INTO hits DEFAULT VALUES;"))
        total = conn.execute(text("SELECT COUNT(*) FROM hits")).scalar()

    # Test Redis: incrémenter un compteur
    visits = r.incr("visits")

    return jsonify(
        message="Flask + Postgres + Redis via Docker Compose",
        db_inserts=total,
        redis_visits=visits
    )
