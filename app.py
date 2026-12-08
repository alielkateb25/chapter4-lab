"""task-service: a tiny Flask + PostgreSQL API used in the Chapter 4 lab.

Endpoints
  GET  /health   liveness/readiness check (does not touch the database)
  GET  /tasks    list all tasks
  POST /tasks    create a task, JSON body: {"title": "..."}
  GET  /version  which release and which pod/container answered
"""
import os
import socket
import time

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "tasks"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
    )


def init_db(retries=10, delay=2):
    """Create the table. Retry a few times: the database may start after the API."""
    for attempt in range(1, retries + 1):
        try:
            with get_conn() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title TEXT NOT NULL,
                        done BOOLEAN NOT NULL DEFAULT FALSE,
                        created_at TIMESTAMP NOT NULL DEFAULT NOW()
                    )
                    """
                )
            conn.close()
            return
        except psycopg2.OperationalError as exc:
            print(f"Database not ready (attempt {attempt}/{retries}): {exc}", flush=True)
            if attempt == retries:
                raise
            time.sleep(delay)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/tasks")
def list_tasks():
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
            rows = cur.fetchall()
    finally:
        conn.close()
    return jsonify([{"id": r[0], "title": r[1], "done": r[2]} for r in rows])


@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
                (title,),
            )
            row = cur.fetchone()
    finally:
        conn.close()
    return jsonify({"id": row[0], "title": row[1], "done": row[2]}), 201


@app.get("/version")
def version():
    return jsonify(version=os.getenv("APP_VERSION", "dev"), pod=socket.gethostname())


init_db()
