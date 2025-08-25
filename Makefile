# General Makefile for shared tasks

setup-cancel-db:
	docker compose exec cancel_detector sh -c "sqlite3 /app/db/cancel_log.db < /app/schema.sql"

setup-customer-db:
	docker compose exec customer_inventory sh -c "sqlite3 /app/db/customer_inventory.db < /app/schema.sql"
