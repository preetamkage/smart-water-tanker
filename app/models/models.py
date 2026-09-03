from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, Column, Date, DateTime, Enum as SAEnum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.database import Base


class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    SUPPLIER = "SUPPLIER"
    ADMIN = "ADMIN"


class BookingStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(30), nullable=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False, default=UserRole.CUSTOMER)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    supplier_profile = relationship("SupplierProfile", back_populates="user", uselist=False)
    customer_bookings = relationship(
        "Booking",
        back_populates="customer",
        foreign_keys="Booking.customer_id",
    )


class SupplierProfile(Base):
    __tablename__ = "supplier_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    business_name = Column(String(200), nullable=False)
    address = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    user = relationship("User", back_populates="supplier_profile")
    tankers = relationship("TankerProfile", back_populates="supplier")


class TankerProfile(Base):
    __tablename__ = "tanker_profiles"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("supplier_profiles.id"), nullable=False)
    vehicle_number = Column(String(50), unique=True, nullable=False)
    capacity_liters = Column(Integer, nullable=False)
    water_type = Column(String(50), nullable=False, default="MUNICIPAL")
    price_per_1000_liters = Column(Float, nullable=False)
    is_available = Column(Boolean, nullable=False, default=True)

    supplier = relationship("SupplierProfile", back_populates="tankers")
    bookings = relationship("Booking", back_populates="tanker")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tanker_id = Column(Integer, ForeignKey("tanker_profiles.id"), nullable=False)
    quantity_liters = Column(Integer, nullable=False)
    delivery_address = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    scheduled_date = Column(Date, nullable=False)
    status = Column(SAEnum(BookingStatus), nullable=False, default=BookingStatus.PENDING)
    base_amount = Column(Float, nullable=False, default=0.0)
    discount_amount = Column(Float, nullable=False, default=0.0)
    total_amount = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    customer = relationship("User", back_populates="customer_bookings", foreign_keys=[customer_id])
    tanker = relationship("TankerProfile", back_populates="bookings")
    status_history = relationship("BookingStatusHistory", back_populates="booking")


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)
    discount_percent = Column(Float, nullable=False)
    max_discount = Column(Float, nullable=True)
    valid_from = Column(DateTime, nullable=False)
    valid_until = Column(DateTime, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)


class BookingStatusHistory(Base):
    __tablename__ = "booking_status_history"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    status = Column(SAEnum(BookingStatus), nullable=False)
    note = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    booking = relationship("Booking", back_populates="status_history")


__all__ = [
    "User",
    "UserRole",
    "SupplierProfile",
    "TankerProfile",
    "Booking",
    "BookingStatus",
    "Offer",
    "BookingStatusHistory",
]
