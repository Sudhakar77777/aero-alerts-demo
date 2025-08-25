--
-- Manually run if neede -- sqlite3 ./data/cancel_log.db < ./cancel_detector/init_db.sql
--

CREATE TABLE IF NOT EXISTS cancel_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id TEXT NOT NULL,
    flight_number TEXT NOT NULL,
    flight_date DATE NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    reason TEXT,
    source TEXT,
    cancelled_at DATETIME,
    added_at DATETIME,
    changed_at DATETIME,
    detected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(flight_number, flight_date)
);

-- Index for faster lookup on flight_id and flight_date
CREATE INDEX IF NOT EXISTS idx_cancel_lookup
ON cancel_log (flight_number, flight_date);


-- Sample Cancel Event Message:
-- {
--   "id": "SEJ1602-1578119400-schedule-0000",
--   "added": "2025-04-30T08:58:52",
--   "changed": "2025-04-30T08:58:52",
--   "flight_number": "SEJ1602",
--   "origin": "VOBZ",
--   "destination": "VOHS",
--   "cancelled": "2020-01-06T06:50:00"    <--- indicates the flight is cancelled --->
-- }