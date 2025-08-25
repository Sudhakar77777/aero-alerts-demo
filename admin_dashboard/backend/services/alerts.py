import sqlite3
import json
import os
from logger import logger
from typing import List, Dict, Any


class DatabaseUnavailableError(Exception):
    pass


# Build absolute paths relative to current file location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")

# Load airline and airport lookup tables
with open(os.path.join(DATA_DIR, "airlines_data.json"), "r") as f:
    airline_lookup = json.load(f)

with open(os.path.join(DATA_DIR, "airports_data.json"), "r") as f:
    airport_lookup = json.load(f)


def get_connection() -> sqlite3.Connection:
    db_path = os.path.join(DATA_DIR, "../db/cancel_log.db")
    try:
        return sqlite3.connect(os.path.abspath(db_path))
    except sqlite3.Error as e:
        logger.exception("Failed to connect to database")
        raise DatabaseUnavailableError("Failed to connect to cancel_log.db")


def get_recent_alerts(page: int = 1, limit: int = 10) -> Dict[str, Any]:
    offset = (page - 1) * limit

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, flight_id, flight_number, flight_date, origin, destination, reason, source, cancelled_at
            FROM cancel_log
            ORDER BY detected_at DESC
            LIMIT ? OFFSET ?
        """, (limit + 1, offset))

        rows = cursor.fetchall()
        conn.close()

    except Exception:
        logger.exception("Failed to fetch recent alerts from DB")
        raise DatabaseUnavailableError("Could not access cancel_log.db")

    has_more = len(rows) > limit
    rows = rows[:limit]

    enriched = []

    for row in rows:
        id, flight_id, flight_number, flight_date, origin, destination, reason, source, cancelled_at = row

        airline_prefix = ''.join(filter(str.isalpha, flight_number.upper()))
        flight_number_digits = ''.join(filter(str.isdigit, flight_number))
        airline_info = airline_lookup.get(airline_prefix, {})
        iata_airline_code = airline_info.get("iata")

        origin_info = airport_lookup.get(origin, {})
        destination_info = airport_lookup.get(destination, {})

        enriched.append({
            "id": id,
            "flight_id": flight_id,
            "airline_name": airline_info.get("name", ""),
            "flight_number": flight_number,
            "iata_flight_number": f"{iata_airline_code or airline_prefix}{flight_number_digits}",
            "flight_date": flight_date,
            "origin": origin,
            "origin_iata": origin_info.get("iata"),
            "origin_airport": origin_info.get("name"),
            "origin_country": origin_info.get("country"),
            "destination": destination,
            "destination_iata": destination_info.get("iata"),
            "destination_airport": destination_info.get("name"),
            "destination_country": destination_info.get("country"),
            "reason": reason,
            "source": source,
            "cancelled_at": cancelled_at
        })

    return {
        "data": enriched,
        "has_more": has_more
    }


def get_cancelled_flights(page: int = 1, limit: int = 30) -> Dict[str, Any]:
    offset = (page - 1) * limit

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT flight_number, flight_date
            FROM cancel_log
            ORDER BY detected_at DESC
            LIMIT ? OFFSET ?
        """, (limit + 1, offset))

        rows = cursor.fetchall()
        conn.close()

    except Exception:
        logger.exception("Failed to fetch cancelled flights from DB")
        raise DatabaseUnavailableError("Could not access cancel_log.db")

    has_more = len(rows) > limit
    rows = rows[:limit]

    enriched = []

    for flight_number, flight_date in rows:
        airline_prefix = ''.join(filter(str.isalpha, flight_number.upper()))
        flight_number_digits = ''.join(filter(str.isdigit, flight_number))
        airline_info = airline_lookup.get(airline_prefix, {})
        iata_airline_code = airline_info.get("iata")

        enriched.append({
            "flight_id": flight_number,
            "flight_date": str(flight_date),
            "label": f"{flight_number} ({iata_airline_code or airline_prefix}{flight_number_digits}) - {flight_date}"
        })

    return {
        "data": enriched,
        "has_more": has_more
    }
