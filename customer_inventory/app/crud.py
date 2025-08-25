from sqlalchemy.orm import Session
from typing import List
from datetime import date
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_
from . import models
from app.logger import logger

DEFAULT_PAGE_SIZE = 10

# --- Booking Handling with Customer data ---


def create_booking(db: Session, payload: dict) -> models.Booking:
    try:
        # Extract customer data
        customer_data = payload["customer"]
        query = db.query(models.Customer).filter(
            or_(
                models.Customer.email == customer_data.get("email"),
                models.Customer.phone == customer_data.get("phone")
            )
        )
        customer = query.first()

        # If no customer is found, create a new one
        if not customer:
            customer = models.Customer(
                email=customer_data.get("email"),
                phone=customer_data.get("phone"),
                whatsapp=customer_data.get("whatsapp"),
                notify_via=",".join(customer_data["notify_via"])
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
            logger.info("Created new customer: id=%s", customer.id)
        else:
            logger.info("Reusing existing customer: id=%s", customer.id)

        # Check if the booking already exists with the same PNR, last_name, flight_id, and flight_date
        existing_booking = db.query(models.Booking).filter(
            models.Booking.pnr == payload["pnr"],
            models.Booking.last_name == payload["last_name"],
            models.Booking.flight_id == payload["flight_id"],
            models.Booking.flight_date == payload["flight_date"]
        ).first()

        if existing_booking:
            logger.info("Booking already exists with pnr=%s, flight_id=%s, flight_date=%s",
                        payload["pnr"], payload["flight_id"], payload["flight_date"])
            return existing_booking  # Return the existing booking without creating a new one

        # If no existing booking, proceed to create a new booking
        booking = models.Booking(
            pnr=payload["pnr"],
            flight_id=payload["flight_id"],
            flight_date=payload["flight_date"],
            customer_id=customer.id,
            first_name=payload["first_name"],
            last_name=payload["last_name"]
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        logger.info("Created booking: id=%s", booking.id)
        return booking

    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Failed to create booking", exc_info=e)
        raise


# --- Booking Lookup by Flight id & Flight date ---


def get_bookings_by_flight(
    db: Session,
    flight_id: str,
    flight_date: date,
    offset: int = 0,
    limit: int = DEFAULT_PAGE_SIZE
) -> List[models.Booking]:
    """Return bookings by flight ID and date (max 10)."""
    limit = min(limit, DEFAULT_PAGE_SIZE)
    logger.debug(f"Fetching bookings for flight_id={flight_id}, date={flight_date}, offset={offset}, limit={limit}")
    return (
        db.query(models.Booking)
        .filter(models.Booking.flight_id == flight_id, models.Booking.flight_date == flight_date)
        .options(joinedload(models.Booking.customer))  # This will join the Customer table
        .offset(offset)
        .limit(limit)
        .all()
    )

# --- Booking Lookup by PNR & Last name ---


def get_bookings_by_pnr(
    db: Session,
    pnr: str,
    last_name: str,
    offset: int = 0,
    limit: int = DEFAULT_PAGE_SIZE
) -> List[models.Booking]:
    """Return bookings by PNR and last name (max 10)."""
    limit = min(limit, DEFAULT_PAGE_SIZE)
    logger.debug(f"Fetching bookings for pnr={pnr}, last_name={last_name}, offset={offset}, limit={limit}")
    return (
        db.query(models.Booking)
        .filter(models.Booking.pnr == pnr, models.Booking.last_name == last_name)
        .options(joinedload(models.Booking.customer))  # This will join the Customer table
        .offset(offset)
        .limit(limit)
        .all()
    )
