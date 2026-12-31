"""
SQLite Database Module
Handles all database operations for the Soil pH Analyser.
"""

import sqlite3
import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "soil_ph_analyser.db")


def get_connection() -> sqlite3.Connection:
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Create the analysis_results table if it does not exist."""
    conn = get_connection()
    try:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            soil_ph REAL NOT NULL,
            nitrogen REAL NOT NULL,
            phosphorus REAL NOT NULL,
            potassium REAL NOT NULL,
            location TEXT DEFAULT '',
            sample_date TEXT DEFAULT '',
            soil_type TEXT DEFAULT '',
            previous_crop TEXT DEFAULT '',
            soil_classification TEXT NOT NULL,
            nutrient_assessment TEXT NOT NULL,
            health_score REAL NOT NULL,
            health_category TEXT NOT NULL,
            fertilizer_recommendations TEXT NOT NULL,
            crop_suggestions TEXT NOT NULL,
            advisory_summary TEXT DEFAULT ''
        )
        """)
        conn.commit()
        logger.info("Database initialised at %s", DB_PATH)
    finally:
        conn.close()


def insert_analysis(data: dict) -> int:
    """Insert a new analysis record and return its ID."""
    conn = get_connection()
    try:
        cursor = conn.execute("""
        INSERT INTO analysis_results (
            timestamp, soil_ph, nitrogen, phosphorus, potassium,
            location, sample_date, soil_type, previous_crop,
            soil_classification, nutrient_assessment,
            health_score, health_category,
            fertilizer_recommendations, crop_suggestions, advisory_summary
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            data["soil_ph"],
            data["nitrogen"],
            data["phosphorus"],
            data["potassium"],
            data.get("location", ""),
            data.get("sample_date", ""),
            data.get("soil_type", ""),
            data.get("previous_crop", ""),
            data["soil_classification"],
            json.dumps(data.get("nutrient_assessment", {})),
            data["health_score"],
            data["health_category"],
            json.dumps(data.get("fertilizer_recommendations", [])),
            json.dumps(data.get("crop_suggestions", [])),
            data.get("advisory_summary", ""),
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_analyses() -> list[dict]:
    """Return all analysis records, newest first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM analysis_results ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_analysis_by_id(record_id: int) -> dict | None:
    """Return a single analysis record by ID."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM analysis_results WHERE id = ?", (record_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def search_analyses(query: str = "", status: str = "",
                    ph_min: float = 0, ph_max: float = 14,
                    health_min: float = 0, health_max: float = 100,
                    soil_type: str = "") -> list[dict]:
    """Search and filter analysis records."""
    conn = get_connection()
    try:
        sql = "SELECT * FROM analysis_results WHERE 1=1"
        params = []

        if query:
            sql += """ AND (
                location LIKE ? OR
                previous_crop LIKE ? OR
                soil_classification LIKE ?
            )"""
            like = f"%{query}%"
            params.extend([like, like, like])

        if status:
            if status == "Healthy":
                sql += " AND health_score >= 70"
            elif status == "Attention":
                sql += " AND health_score >= 40 AND health_score < 70"
            elif status == "Critical":
                sql += " AND health_score < 40"

        sql += " AND soil_ph BETWEEN ? AND ?"
        params.extend([ph_min, ph_max])

        sql += " AND health_score BETWEEN ? AND ?"
        params.extend([health_min, health_max])

        if soil_type:
            sql += " AND soil_type = ?"
            params.append(soil_type)

        sql += " ORDER BY id DESC"
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_analysis(record_id: int, data: dict) -> bool:
    """Update an existing analysis record."""
    conn = get_connection()
    try:
        conn.execute("""
        UPDATE analysis_results SET
            soil_ph=?, nitrogen=?, phosphorus=?, potassium=?,
            location=?, sample_date=?, soil_type=?, previous_crop=?,
            soil_classification=?, nutrient_assessment=?,
            health_score=?, health_category=?,
            fertilizer_recommendations=?, crop_suggestions=?, advisory_summary=?
        WHERE id=?
        """, (
            data["soil_ph"], data["nitrogen"], data["phosphorus"],
            data["potassium"], data.get("location", ""),
            data.get("sample_date", ""), data.get("soil_type", ""),
            data.get("previous_crop", ""), data["soil_classification"],
            json.dumps(data.get("nutrient_assessment", {})),
            data["health_score"], data["health_category"],
            json.dumps(data.get("fertilizer_recommendations", [])),
            json.dumps(data.get("crop_suggestions", [])),
            data.get("advisory_summary", ""),
            record_id,
        ))
        conn.commit()
        return conn.total_changes > 0
    finally:
        conn.close()


def delete_analysis(record_id: int) -> bool:
    """Delete an analysis record by ID."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM analysis_results WHERE id = ?", (record_id,))
        conn.commit()
        return conn.total_changes > 0
    finally:
        conn.close()


def get_dashboard_stats() -> dict:
    """Return aggregate statistics for the dashboard."""
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM analysis_results").fetchone()[0]
        if total == 0:
            return {
                "total": 0, "avg_ph": 0, "avg_health": 0,
                "healthy": 0, "attention": 0, "critical": 0,
                "ph_distribution": [], "health_over_time": [],
                "recent": [],
            }

        avg_ph = conn.execute("SELECT ROUND(AVG(soil_ph),1) FROM analysis_results").fetchone()[0]
        avg_health = conn.execute("SELECT ROUND(AVG(health_score),0) FROM analysis_results").fetchone()[0]
        healthy = conn.execute("SELECT COUNT(*) FROM analysis_results WHERE health_score >= 70").fetchone()[0]
        attention = conn.execute("SELECT COUNT(*) FROM analysis_results WHERE health_score >= 40 AND health_score < 70").fetchone()[0]
        critical = conn.execute("SELECT COUNT(*) FROM analysis_results WHERE health_score < 40").fetchone()[0]

        # pH distribution
        ph_dist = conn.execute("""
            SELECT
                CASE
                    WHEN soil_ph < 4.5 THEN 'Very Acidic (0-4.5)'
                    WHEN soil_ph < 6.5 THEN 'Acidic (4.5-6.5)'
                    WHEN soil_ph <= 7.5 THEN 'Neutral (6.5-7.5)'
                    WHEN soil_ph <= 8.5 THEN 'Alkaline (7.5-8.5)'
                    ELSE 'Very Alkaline (8.5+)'
                END AS ph_range,
                COUNT(*) as count
            FROM analysis_results
            GROUP BY ph_range
        """).fetchall()

        # Health over time (last 20 records)
        health_time = conn.execute("""
            SELECT timestamp, health_score, soil_ph
            FROM analysis_results
            ORDER BY id DESC LIMIT 20
        """).fetchall()

        # Recent 5
        recent = conn.execute("""
            SELECT id, timestamp, soil_ph, health_score, soil_classification
            FROM analysis_results ORDER BY id DESC LIMIT 5
        """).fetchall()

        return {
            "total": total,
            "avg_ph": avg_ph or 0,
            "avg_health": avg_health or 0,
            "healthy": healthy,
            "attention": attention,
            "critical": critical,
            "ph_distribution": [dict(r) for r in ph_dist],
            "health_over_time": [dict(r) for r in health_time],
            "recent": [dict(r) for r in recent],
        }
    finally:
        conn.close()


# Initialise DB on import
init_db()