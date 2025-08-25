-- db/schema.sql
CREATE TABLE IF NOT EXISTS notification_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT NOT NULL,
    pnr TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    flight_id TEXT NOT NULL,
    flight_date TEXT NOT NULL, -- ISO date format
    channel TEXT NOT NULL,     -- 'whatsapp', 'sms', 'email'
    contact_value TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('QUEUED', 'SENT', 'FAILED', 'RETRY')),
    retry_count INTEGER NOT NULL DEFAULT 0,
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    retry_time TEXT, -- This column stores the time of the last retry attempt
    error_message TEXT
);

-- Prevent duplicate sends for same customer -> booking_id, last_name, flight_id, flight_date, channel, and retry attempt
CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_notification
ON notification_log (booking_id, last_name, flight_id, flight_date, channel, retry_count);
