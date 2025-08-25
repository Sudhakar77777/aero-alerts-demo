import time
import threading
from logger import logger
from notifier.dispatcher import NotificationDispatcher
from notifier.processor import process_notifications
from wsgiref.simple_server import WSGIServer, WSGIRequestHandler, make_server


dispatcher = NotificationDispatcher()

# Shared status for health check
dispatcher_status = {"alive": True}
processor_status = {"alive": True}


def run_dispatcher():
    while True:
        try:
            dispatcher.run()
            dispatcher_status["alive"] = True
        except Exception as e:
            logger.exception("Dispatcher error: %s", e)
            dispatcher_status["alive"] = False
        time.sleep(1)  # Prevent tight loop


def run_processor():
    while True:
        try:
            process_notifications()
            processor_status["alive"] = True
        except Exception as e:
            logger.exception("Processor error: %s", e)
            processor_status["alive"] = False
        time.sleep(1)  # Prevent tight loop


class CustomWSGIRequestHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        logger.info(format % args)


def start_metrics_server() -> None:
    def wsgi_app(environ, start_response):
        path = environ.get('PATH_INFO', '')

        if path == '/health':
            status = '200 OK'
            headers = [('Content-Type', 'application/json')]
            start_response(status, headers)
            return [b'{"status": "ok"}']

        else:
            status = '404 Not Found'
            headers = [('Content-Type', 'text/plain')]
            start_response(status, headers)
            return [b'Not Found']

    logger.info("Starting metrics and health server on port 8000...")
    try:
        httpd = make_server('', 8000, wsgi_app, handler_class=CustomWSGIRequestHandler)
        httpd.serve_forever()
    except Exception as e:
        logger.exception(f"Failed to start metrics/health server: {e}")


def main():
    logger.info("Starting background processes...")

    # Run dispatcher and processor in separate threads
    threading.Thread(target=run_dispatcher, name="DispatcherThread", daemon=True).start()
    threading.Thread(target=run_processor, name="ProcessorThread", daemon=True).start()

    # Run health check in a separate thread
    threading.Thread(target=start_metrics_server, name="HealthCheckThread", daemon=True).start()

    # Keep main thread alive
    while True:
        time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.exception(f"Error in background tasks: {e}")
