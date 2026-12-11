"""
Pure-Python Dual-Database Layer (MySQL via PyMySQL + SQLite3 fallback).
Avoids Cython DLL dependencies while supporting full MySQL 8+ and zero-config SQLite.
"""
import json
import os
import sqlite3
from urllib.parse import urlparse
import pymysql
import pymysql.cursors
from flask import g


class Database:
    def __init__(self):
        self.mode = "sqlite"
        self.sqlite_path = None
        self.mysql_cfg = {}

    def init_app(self, app):
        uri = app.config["SQLALCHEMY_DATABASE_URI"]
        if uri.startswith("mysql"):
            self.mode = "mysql"
            parsed = urlparse(uri.replace("mysql+pymysql://", "mysql://"))
            self.mysql_cfg = {
                "host": parsed.hostname or "localhost",
                "port": parsed.port or 3306,
                "user": parsed.username or "root",
                "password": parsed.password or "",
                "database": parsed.path.lstrip("/") or "agrismart_ai",
                "charset": "utf8mb4",
                "cursorclass": pymysql.cursors.DictCursor,
                "autocommit": False,
            }
        else:
            self.mode = "sqlite"
            self.sqlite_path = uri.replace("sqlite:///", "")
            os.makedirs(os.path.dirname(self.sqlite_path), exist_ok=True)

        @app.teardown_appcontext
        def close_conn(exception=None):
            conn = g.pop("db_conn", None)
            if conn is not None:
                conn.close()

    def get_conn(self):
        if "db_conn" not in g:
            if self.mode == "mysql":
                g.db_conn = pymysql.connect(**self.mysql_cfg)
            else:
                conn = sqlite3.connect(self.sqlite_path, check_same_thread=False)
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA foreign_keys = ON")
                g.db_conn = conn
        return g.db_conn

    def _adapt_sql(self, sql: str) -> str:
        if self.mode == "mysql":
            return sql.replace("?", "%s")
        return sql

    def query_all(self, sql: str, params: tuple = ()) -> list[dict]:
        conn = self.get_conn()
        q = self._adapt_sql(sql)
        cur = conn.cursor()
        cur.execute(q, params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]

    def query_one(self, sql: str, params: tuple = ()) -> dict | None:
        conn = self.get_conn()
        q = self._adapt_sql(sql)
        cur = conn.cursor()
        cur.execute(q, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def execute(self, sql: str, params: tuple = (), commit: bool = True) -> int:
        conn = self.get_conn()
        q = self._adapt_sql(sql)
        cur = conn.cursor()
        cur.execute(q, params)
        last_id = cur.lastrowid
        if commit:
            conn.commit()
        return int(last_id) if last_id is not None else 0

    def init_schema(self):
        """Create all 9 tables in SQLite (or MySQL if not already created)."""
        if self.mode == "mysql":
            stmts = _MYSQL_TABLES
        else:
            stmts = _SQLITE_TABLES
        conn = self.get_conn()
        cur = conn.cursor()
        for stmt in stmts:
            cur.execute(stmt)
        conn.commit()


def parse_json_field(val, default):
    if val is None:
        return default
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return default


_SQLITE_TABLES = [
    """CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'farmer',
        phone TEXT,
        location TEXT DEFAULT 'Pune, India',
        farm_size_hectares REAL NOT NULL DEFAULT 2.5,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )""",
    """CREATE TABLE IF NOT EXISTS crop_catalog (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        season TEXT NOT NULL,
        ideal_n_min REAL NOT NULL,
        ideal_n_max REAL NOT NULL,
        ideal_p_min REAL NOT NULL,
        ideal_p_max REAL NOT NULL,
        ideal_k_min REAL NOT NULL,
        ideal_k_max REAL NOT NULL,
        ideal_ph_min REAL NOT NULL,
        ideal_ph_max REAL NOT NULL,
        water_requirement_mm REAL NOT NULL,
        description TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )""",
    """CREATE TABLE IF NOT EXISTS crop_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        nitrogen REAL NOT NULL,
        phosphorus REAL NOT NULL,
        potassium REAL NOT NULL,
        temperature REAL NOT NULL,
        humidity REAL NOT NULL,
        ph REAL NOT NULL,
        rainfall REAL NOT NULL,
        recommended_crop TEXT NOT NULL,
        confidence REAL NOT NULL,
        top_alternatives TEXT,
        explanation TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS yield_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        crop TEXT NOT NULL,
        region TEXT NOT NULL,
        season TEXT NOT NULL,
        area_hectares REAL NOT NULL,
        rainfall_mm REAL NOT NULL,
        temperature_c REAL NOT NULL,
        fertilizer_kg_per_ha REAL NOT NULL,
        pesticide_kg_per_ha REAL NOT NULL,
        predicted_yield_ton_per_ha REAL NOT NULL,
        total_expected_production_tons REAL NOT NULL,
        explanation TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS disease_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        image_filename TEXT NOT NULL,
        crop_type TEXT,
        detected_disease TEXT NOT NULL,
        confidence REAL NOT NULL,
        severity TEXT NOT NULL,
        treatment_advice TEXT NOT NULL,
        prevention_tips TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS fertilizer_recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        crop TEXT NOT NULL,
        soil_type TEXT NOT NULL,
        nitrogen REAL NOT NULL,
        phosphorus REAL NOT NULL,
        potassium REAL NOT NULL,
        ph REAL NOT NULL,
        moisture REAL NOT NULL,
        recommended_fertilizer TEXT NOT NULL,
        dosage_kg_per_ha REAL NOT NULL,
        nutrient_status TEXT,
        application_guide TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS irrigation_schedules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        crop TEXT NOT NULL,
        soil_type TEXT NOT NULL,
        soil_moisture REAL NOT NULL,
        temperature REAL NOT NULL,
        humidity REAL NOT NULL,
        rainfall_forecast_mm REAL NOT NULL,
        growth_stage TEXT NOT NULL,
        irrigation_needed INTEGER NOT NULL,
        recommended_water_mm REAL NOT NULL,
        frequency_days INTEGER NOT NULL,
        best_time_of_day TEXT NOT NULL,
        schedule_notes TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'scheduled',
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        message TEXT NOT NULL,
        provider TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        module TEXT NOT NULL,
        details TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )""",
    """CREATE TABLE IF NOT EXISTS iot_sensor_readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        device_id TEXT NOT NULL DEFAULT 'ESP32-NODE-01',
        soil_moisture REAL NOT NULL,
        temperature REAL NOT NULL,
        humidity REAL NOT NULL,
        soil_ph REAL DEFAULT 6.5,
        pump_state TEXT NOT NULL DEFAULT 'OFF',
        operating_mode TEXT NOT NULL DEFAULT 'auto',
        is_simulated INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS market_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop TEXT NOT NULL,
        market_name TEXT NOT NULL,
        state TEXT NOT NULL,
        min_price REAL NOT NULL,
        max_price REAL NOT NULL,
        modal_price REAL NOT NULL,
        unit TEXT NOT NULL DEFAULT 'INR/Quintal',
        price_type TEXT NOT NULL DEFAULT 'historical',
        recorded_date TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS profit_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        crop TEXT NOT NULL,
        area_hectares REAL NOT NULL,
        seed_cost REAL NOT NULL,
        fertilizer_cost REAL NOT NULL,
        labor_cost REAL NOT NULL,
        irrigation_cost REAL NOT NULL,
        transport_cost REAL NOT NULL,
        total_cost REAL NOT NULL,
        expected_yield_tons REAL NOT NULL,
        selling_price_per_ton REAL NOT NULL,
        expected_revenue REAL NOT NULL,
        net_profit REAL NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        severity TEXT NOT NULL DEFAULT 'info',
        category TEXT NOT NULL DEFAULT 'system',
        is_read INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS government_schemes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        category TEXT NOT NULL,
        state TEXT NOT NULL DEFAULT 'All India',
        eligibility TEXT NOT NULL,
        subsidy_details TEXT NOT NULL,
        official_url TEXT NOT NULL,
        last_updated TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS farms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        crop TEXT NOT NULL,
        area_hectares REAL NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        soil_type TEXT NOT NULL DEFAULT 'Loamy',
        notes TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS expert_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expert_id INTEGER NOT NULL,
        target_type TEXT NOT NULL,
        target_id INTEGER NOT NULL,
        advisory_note TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (expert_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
]

_MYSQL_TABLES = [
    """CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        full_name VARCHAR(120) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role ENUM('farmer', 'admin') NOT NULL DEFAULT 'farmer',
        phone VARCHAR(30) NULL,
        location VARCHAR(150) NULL,
        farm_size_hectares FLOAT NOT NULL DEFAULT 2.5,
        is_active BOOLEAN NOT NULL DEFAULT TRUE,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS crop_catalog (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(80) NOT NULL UNIQUE,
        season VARCHAR(60) NOT NULL,
        ideal_n_min FLOAT NOT NULL,
        ideal_n_max FLOAT NOT NULL,
        ideal_p_min FLOAT NOT NULL,
        ideal_p_max FLOAT NOT NULL,
        ideal_k_min FLOAT NOT NULL,
        ideal_k_max FLOAT NOT NULL,
        ideal_ph_min FLOAT NOT NULL,
        ideal_ph_max FLOAT NOT NULL,
        water_requirement_mm FLOAT NOT NULL,
        description TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS crop_predictions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        nitrogen FLOAT NOT NULL,
        phosphorus FLOAT NOT NULL,
        potassium FLOAT NOT NULL,
        temperature FLOAT NOT NULL,
        humidity FLOAT NOT NULL,
        ph FLOAT NOT NULL,
        rainfall FLOAT NOT NULL,
        recommended_crop VARCHAR(80) NOT NULL,
        confidence FLOAT NOT NULL,
        top_alternatives TEXT NULL,
        explanation TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS yield_predictions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        crop VARCHAR(80) NOT NULL,
        region VARCHAR(100) NOT NULL,
        season VARCHAR(60) NOT NULL,
        area_hectares FLOAT NOT NULL,
        rainfall_mm FLOAT NOT NULL,
        temperature_c FLOAT NOT NULL,
        fertilizer_kg_per_ha FLOAT NOT NULL,
        pesticide_kg_per_ha FLOAT NOT NULL,
        predicted_yield_ton_per_ha FLOAT NOT NULL,
        total_expected_production_tons FLOAT NOT NULL,
        explanation TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS disease_reports (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        image_filename VARCHAR(255) NOT NULL,
        crop_type VARCHAR(80) NULL,
        detected_disease VARCHAR(120) NOT NULL,
        confidence FLOAT NOT NULL,
        severity VARCHAR(40) NOT NULL,
        treatment_advice TEXT NOT NULL,
        prevention_tips TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS fertilizer_recommendations (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        crop VARCHAR(80) NOT NULL,
        soil_type VARCHAR(60) NOT NULL,
        nitrogen FLOAT NOT NULL,
        phosphorus FLOAT NOT NULL,
        potassium FLOAT NOT NULL,
        ph FLOAT NOT NULL,
        moisture FLOAT NOT NULL,
        recommended_fertilizer VARCHAR(100) NOT NULL,
        dosage_kg_per_ha FLOAT NOT NULL,
        nutrient_status TEXT NULL,
        application_guide TEXT NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS irrigation_schedules (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        crop VARCHAR(80) NOT NULL,
        soil_type VARCHAR(60) NOT NULL,
        soil_moisture FLOAT NOT NULL,
        temperature FLOAT NOT NULL,
        humidity FLOAT NOT NULL,
        rainfall_forecast_mm FLOAT NOT NULL,
        growth_stage VARCHAR(60) NOT NULL,
        irrigation_needed BOOLEAN NOT NULL,
        recommended_water_mm FLOAT NOT NULL,
        frequency_days INT NOT NULL,
        best_time_of_day VARCHAR(60) NOT NULL,
        schedule_notes TEXT NOT NULL,
        status VARCHAR(30) NOT NULL DEFAULT 'scheduled',
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS chat_messages (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        role VARCHAR(20) NOT NULL,
        message TEXT NOT NULL,
        provider VARCHAR(50) NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS activity_logs (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NULL,
        action VARCHAR(100) NOT NULL,
        module VARCHAR(60) NOT NULL,
        details TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )""",
    """CREATE TABLE IF NOT EXISTS iot_sensor_readings (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        device_id VARCHAR(60) NOT NULL DEFAULT 'ESP32-NODE-01',
        soil_moisture FLOAT NOT NULL,
        temperature FLOAT NOT NULL,
        humidity FLOAT NOT NULL,
        soil_ph FLOAT DEFAULT 6.5,
        pump_state VARCHAR(10) NOT NULL DEFAULT 'OFF',
        operating_mode VARCHAR(20) NOT NULL DEFAULT 'auto',
        is_simulated BOOLEAN NOT NULL DEFAULT TRUE,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS market_prices (
        id INT AUTO_INCREMENT PRIMARY KEY,
        crop VARCHAR(80) NOT NULL,
        market_name VARCHAR(120) NOT NULL,
        state VARCHAR(80) NOT NULL,
        min_price FLOAT NOT NULL,
        max_price FLOAT NOT NULL,
        modal_price FLOAT NOT NULL,
        unit VARCHAR(40) NOT NULL DEFAULT 'INR/Quintal',
        price_type VARCHAR(30) NOT NULL DEFAULT 'historical',
        recorded_date VARCHAR(20) NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS profit_reports (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        crop VARCHAR(80) NOT NULL,
        area_hectares FLOAT NOT NULL,
        seed_cost FLOAT NOT NULL,
        fertilizer_cost FLOAT NOT NULL,
        labor_cost FLOAT NOT NULL,
        irrigation_cost FLOAT NOT NULL,
        transport_cost FLOAT NOT NULL,
        total_cost FLOAT NOT NULL,
        expected_yield_tons FLOAT NOT NULL,
        selling_price_per_ton FLOAT NOT NULL,
        expected_revenue FLOAT NOT NULL,
        net_profit FLOAT NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS notifications (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        title VARCHAR(150) NOT NULL,
        message TEXT NOT NULL,
        severity VARCHAR(20) NOT NULL DEFAULT 'info',
        category VARCHAR(40) NOT NULL DEFAULT 'system',
        is_read BOOLEAN NOT NULL DEFAULT FALSE,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS government_schemes (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(180) NOT NULL UNIQUE,
        category VARCHAR(80) NOT NULL,
        state VARCHAR(80) NOT NULL DEFAULT 'All India',
        eligibility TEXT NOT NULL,
        subsidy_details TEXT NOT NULL,
        official_url VARCHAR(255) NOT NULL,
        last_updated VARCHAR(30) NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS farms (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        name VARCHAR(120) NOT NULL,
        crop VARCHAR(80) NOT NULL,
        area_hectares FLOAT NOT NULL,
        latitude FLOAT NOT NULL,
        longitude FLOAT NOT NULL,
        soil_type VARCHAR(60) NOT NULL DEFAULT 'Loamy',
        notes TEXT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS expert_reviews (
        id INT AUTO_INCREMENT PRIMARY KEY,
        expert_id INT NOT NULL,
        target_type VARCHAR(40) NOT NULL,
        target_id INT NOT NULL,
        advisory_note TEXT NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (expert_id) REFERENCES users(id) ON DELETE CASCADE
    )""",
]

db = Database()
