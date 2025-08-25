import sqlite3
from logger import logger
from typing import Any
from datetime import date


DEFAULT_PAGE_SIZE = 10


def get_connection():
    return sqlite3.connect("/app/db/customer_inventory.db")


def get_bookings_by_flight(
    flight_id: str,
    flight_date: date,
    page: int = 1,
    limit: int = DEFAULT_PAGE_SIZE,
) -> dict:
    """Return bookings by flight ID and date with pagination using raw SQL."""
    limit = min(max(1, limit), DEFAULT_PAGE_SIZE)
    page = max(1, page)
    offset = (page - 1) * limit

    logger.debug(
        f"Fetching bookings for flight_id={flight_id}, date={flight_date}, page={page}, offset={offset}, limit={limit}")

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT 
        b.id AS booking_id, 
        b.flight_id, 
        b.flight_date, 
        b.pnr, 
        b.first_name, 
        b.last_name, 
        b.created_at,
        c.id AS customer_id, 
        c.email,
        c.phone,
        c.whatsapp,
        c.notify_via,
        c.created_at
    FROM bookings b
    JOIN customers c ON b.customer_id = c.id
    WHERE b.flight_id = ? AND b.flight_date = ?
    ORDER BY b.id ASC
    LIMIT ? OFFSET ?
    """
    try:
        cursor.execute(query, (flight_id, flight_date.isoformat(), limit, offset))
        rows = cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Error fetching data from the database: {e}")
        return {"data": [], "has_more": False}

    conn.close()

    has_more = len(rows) == limit

    return {
        "data": [
            {
                "booking_id": row[0],
                "flight_id": row[1],
                "flight_date": row[2],
                "pnr": row[3],
                "first_name": row[4],
                "last_name": row[5],
                "created_at": row[6],
                "customer": {
                    "id": row[7],
                    "email": row[8],
                    "phone": row[9],
                    "whatsapp": row[10],
                    "notify_via": row[11],
                    "created_at": row[12]
                }
            }
            for row in rows
        ],
        "has_more": has_more
    }
