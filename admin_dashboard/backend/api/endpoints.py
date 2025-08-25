from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from services import alerts, notifications, health, test_cancel_service
from utils.auth import (
    get_current_user,
    create_access_token,
    verify_password,
    hash_password,
)
from logger import logger  # Importing the logger


router = APIRouter()

# Dummy user store with hashed passwords (replace with real DB)
fake_users_db = {
    "aero": {
        "username": "aero",
        "hashed_password": hash_password("alert123")
    }
}


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    # ✅ For Swagger OAuth2 login -→ for Swagger UI (OAuth2PasswordBearer flow)
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        logger.warning(f"Failed login attempt for user: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user["username"]})
    logger.info(f"User {form_data.username} logged in successfully.")
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login")
def login_json(request: LoginRequest):
    # ✅ For frontend apps like React -→ for React frontend (manual POST /login with JSON body)
    user = fake_users_db.get(request.username)
    if not user or not verify_password(request.password, user["hashed_password"]):
        logger.warning(f"Failed login attempt for user: {request.username}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": request.username})
    logger.info(f"User {request.username} logged in successfully.")
    return {"access_token": access_token, "token_type": "bearer"}


# Auth-protected routes

@router.get("/alerts/recent")
def get_recent_alerts(
    page: int = Query(1, gt=0),
    limit: int = Query(10, gt=0, le=100),
    user: dict = Depends(get_current_user)
):
    logger.info(f"Fetching recent alerts with page={page}, limit={limit}")
    return alerts.get_recent_alerts(page=page, limit=limit)


@router.get("/cancelled/flights")
def get_cancelled_flights(page: int = 1, limit: int = 30, user: dict = Depends(get_current_user)):
    logger.info(f"Fetching cancelled flights with page={page}, limit={limit}")
    return alerts.get_cancelled_flights(page=page, limit=limit)


@router.get("/notifications/sent")
def get_sent_notifications(
    flight_id: str = Query(None, description="Filter by flight ID"),
    flight_date: str = Query(None, description="Filter by flight date"),
    page: int = Query(1, ge=1, description="Page number for pagination"),
    limit: int = Query(10, le=300, description="Number of results per page"),
    user: dict = Depends(get_current_user)
):
    logger.info(
        f"Fetching sent notifications with flight_id={flight_id}, flight_date={flight_date}, page={page}, limit={limit}")
    return notifications.get_sent_notifications(
        flight_id=flight_id,
        flight_date=flight_date,
        page=page,
        limit=limit
    )


@router.get("/health")
def get_service_status():
    # Simple health endpoint for monitoring (no auth required)
    logger.info("Health check request received.")
    return {"status": "ok"}

@router.get("/services/status")
def get_service_status(user: dict = Depends(get_current_user)):
    logger.info("Fetching service status for all services.")
    return health.check_all_services()

@router.post("/services/test-cancel")
def inject_test_cancellation(data: dict, user: dict = Depends(get_current_user)):
    logger.info("Publishing cancel event to Kafka.")
    return test_cancel_service.inject_kafka_test_event(data)
