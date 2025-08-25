from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from collections.abc import Generator
from datetime import date, datetime
from typing import Annotated
from . import crud, database
from app.logger import logger

app = FastAPI()

# Allow frontend at localhost:5173
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # or ["*"] for all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---


class CustomerPayload(BaseModel):
    email: EmailStr | None = None
    phone: str | None = None
    whatsapp: str | None = None
    notify_via: list[str]  # e.g., ["email", "whatsapp"]


class BookingRequest(BaseModel):
    pnr: str
    first_name: str
    last_name: str
    flight_id: str
    flight_date: date
    customer: CustomerPayload


class BookingResponse(BaseModel):
    status: str
    booking_id: int
    pnr: str
    first_name: str
    last_name: str
    flight_id: str
    flight_date: date
    customer: CustomerPayload
    created_at: datetime

# --- Dependencies ---


def get_db() -> Generator[Session, None, None]:
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Routes ---


@app.post("/bookings", response_model=BookingResponse)
def receive_booking(
    payload: BookingRequest,
    db: Annotated[Session, Depends(get_db)]
):
    logger.info("Received booking for PNR: %s, Customer: %s %s",
                payload.pnr, payload.first_name, payload.last_name)

    valid_channels = {"email", "whatsapp", "sms"}
    if bad_channels := set(payload.customer.notify_via) - valid_channels:
        logger.warning("Invalid notify_via: %s", bad_channels)
        raise HTTPException(status_code=400, detail=f"Invalid notify_via: {bad_channels}")

    try:
        # Save the booking (assuming `crud.create_booking` saves to DB and returns a booking object)
        booking = crud.create_booking(db, payload.dict())

        # Build the response
        response = BookingResponse(
            status="success",
            booking_id=booking.id,
            pnr=payload.pnr,
            first_name=payload.first_name,
            last_name=payload.last_name,
            flight_id=payload.flight_id,
            flight_date=payload.flight_date,
            customer=payload.customer,  # Customer data from the payload
            created_at=booking.created_at
        )

        logger.info("Booking saved: ID=%d", booking.id)
        return response
    except Exception as e:
        logger.exception("Failed to process booking")
        raise HTTPException(status_code=500, detail="Internal server error")

# --- Read APIs ---


@app.get("/bookings/flight", response_model=list[BookingResponse])
def read_bookings_by_flight(flight_id: str, flight_date: date, db: Annotated[Session, Depends(get_db)]):
    bookings = crud.get_bookings_by_flight(db, flight_id, flight_date)
    if not bookings:
        raise HTTPException(status_code=404, detail="No bookings found for this flight")
    # Return full booking data in the updated response model format
    return [
        BookingResponse(
            status="success",
            booking_id=booking.id,
            pnr=booking.pnr,
            first_name=booking.first_name,
            last_name=booking.last_name,
            flight_id=booking.flight_id,
            flight_date=booking.flight_date,
            customer=CustomerPayload(  # Fix here
                email=booking.customer.email,
                phone=booking.customer.phone,
                whatsapp=booking.customer.whatsapp,
                notify_via=booking.customer.notify_via.split(",")
            ),
            created_at=booking.created_at
        )
        for booking in bookings
    ]


@app.get("/bookings/pnr", response_model=list[BookingResponse])
def read_bookings_by_pnr(pnr: str, last_name: str, db: Annotated[Session, Depends(get_db)]):
    bookings = crud.get_bookings_by_pnr(db, pnr, last_name)
    if not bookings:
        raise HTTPException(status_code=404, detail="No bookings found for this PNR and last name")
    # Return full booking data in the updated response model format
    return [
        BookingResponse(
            status="success",
            booking_id=booking.id,
            pnr=booking.pnr,
            first_name=booking.first_name,
            last_name=booking.last_name,
            flight_id=booking.flight_id,
            flight_date=booking.flight_date,
            customer=CustomerPayload(  # Fix here
                email=booking.customer.email,
                phone=booking.customer.phone,
                whatsapp=booking.customer.whatsapp,
                notify_via=booking.customer.notify_via.split(",")
            ),
            created_at=booking.created_at
        )
        for booking in bookings
    ]

# --- Global Error Handler ---


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception during request")
    return JSONResponse(status_code=500, content={"detail": "Unexpected server error"})

# --- Healthcheck ---


@app.get("/health")
def health_check():
    return {"status": "healthy"}
