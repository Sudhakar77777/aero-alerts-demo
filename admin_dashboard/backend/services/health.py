# admin_dashboard/backend/services/health.py
import requests


def check_all_services() -> dict[str, dict[str, str]]:
    return {
        "source_data_connector": _ping("http://source_data_connector:8000/health"),
        "cancel_detector": _ping("http://cancel_detector:8000/health"),
        "notification_dispatcher": _ping("http://notification_dispatcher:8000/health"),
        "customer_inventory": _ping("http://customer_inventory:8000/health"),
        "admin_dashboard": {"status": "up"},
    }


def _ping(url: str) -> dict[str, str]:
    try:
        response = requests.get(url, timeout=2)
        return {"status": "up"} if response.status_code == 200 else {"status": "down"}
    except requests.RequestException:
        return {"status": "down"}
