# ============================================================
# config.py — Application Configuration
# Online Examination System
# ============================================================

import os


class Config:
    # ── Flask Secret Key (change in production!) ──────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'exam-system-secret-key-2024-change-in-prod')

    # ── MySQL Database Settings ───────────────────────────────
    MYSQL_HOST     = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER     = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB       = os.environ.get('MYSQL_DB', 'online_exam_db')
    MYSQL_PORT     = int(os.environ.get('MYSQL_PORT', 3306))

    # ── Session settings ─────────────────────────────────────
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour

    # ── Application Settings ──────────────────────────────────
    DEBUG = os.environ.get('FLASK_DEBUG', 'True') == 'True'
    HOST  = '0.0.0.0'
    PORT  = 5000
