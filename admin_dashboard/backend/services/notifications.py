import sqlite3
from typing import Dict, Any, List
from logger import logger


def get_connection() -> sqlite3.Connection:
    try:
        conn = sqlite3.connect("/app/db/notification_log.db")
        logger.debug("Connected to notification_log.db successfully")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Failed to connect to DB: {e}")
        raise


def get_sent_notifications(
    flight_id: str | None = None,
    flight_date: str | None = None,
    page: int = 1,
    limit: int = 10
) -> Dict[str, Any]:
    logger.info(
        f"Fetching sent notifications - flight_id={flight_id}, flight_date={flight_date}, page={page}, limit={limit}")

    offset = (page - 1) * limit

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT id, booking_id, pnr, first_name, last_name, flight_id, flight_date,
               channel, contact_value, status, retry_count, timestamp, retry_time, error_message
        FROM notification_log
        WHERE 1=1
    """
    parameters: List[Any] = []

    if flight_id:
        query += " AND flight_id = ?"
        parameters.append(flight_id)

    if flight_date:
        query += " AND flight_date = ?"
        parameters.append(flight_date)

    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    parameters.extend([limit + 1, offset])

    try:
        logger.debug(f"Executing SQL query: {query.strip()} with parameters: {parameters}")
        cursor.execute(query, parameters)
        rows = cursor.fetchall()
        logger.debug(f"Query returned {len(rows)} rows")
    except sqlite3.Error as e:
        logger.error(f"Error executing query: {e}")
        raise
    finally:
        conn.close()

    has_more = len(rows) > limit
    rows = rows[:limit]

    result = {
        "data": [
            {
                "id": row[0],
                "booking_id": row[1],
                "pnr": row[2],
                "first_name": row[3],
                "last_name": row[4],
                "flight_id": row[5],
                "flight_date": row[6],
                "channel": row[7],
                "contact_value": row[8],
                "status": row[9],
                "retry_count": row[10],
                "timestamp": row[11],
                "retry_time": row[12],
                "error_message": row[13]
            }
            for row in rows
        ],
        "has_more": has_more
    }

    logger.info(f"Returning {len(result['data'])} notifications (has_more={has_more})")
    return result
