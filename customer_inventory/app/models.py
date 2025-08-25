from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

# --- Customers Table ---

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    whatsapp = Column(String, nullable=True)
    notify_via = Column(String, nullable=False)  # e.g., 'email,whatsapp'
    created_at = Column(DateTime, server_default=func.now())
    # Reverse relationship to Bookings -- may need in future??
    bookings = relationship("Booking", back_populates="customer")

# --- Bookings Table ---

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    pnr = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    flight_id = Column(String, nullable=False)
    flight_date = Column(Date, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    # Create the relationship
    customer = relationship("Customer", back_populates="bookings")

    __table_args__ = (
        UniqueConstraint("pnr", "last_name", "flight_id", "flight_date", name="idx_unique_booking"),
        {'sqlite_autoincrement': True},
    )
