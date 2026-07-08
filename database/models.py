"""
database/models.py
-------------------
SQLAlchemy ORM models for the MindConnect platform.

Tables:
    - User            (patients / base account info)
    - Psychologist     (professional profile, linked 1-1 to a User with role='psychologist')
    - Admin            (platform administrators, linked 1-1 to a User with role='admin')
    - Appointment      (bookings between patients and psychologists)
    - Payment          (payment/invoice records tied to appointments)
    - Review           (patient reviews of psychologists)
    - Message          (secure chat messages between patient and psychologist)
    - Notification     (in-app notifications for any user)

All monetary values are stored as REAL (float) representing the platform's
base currency unit. All datetimes are stored in UTC.
"""

from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Enum
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    """Base account table. Every person on the platform (patient, psychologist,
    admin) has exactly one row here. Role-specific data lives in the
    Psychologist / Admin tables, linked by user_id."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum("patient", "psychologist", "admin", name="user_role"),
                  nullable=False, default="patient")
    phone = Column(String(30), nullable=True)
    gender = Column(String(20), nullable=True)
    date_of_birth = Column(String(10), nullable=True)  # stored as YYYY-MM-DD
    profile_photo = Column(String(255), nullable=True)  # path to uploaded image
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    psychologist_profile = relationship(
        "Psychologist", back_populates="user", uselist=False,
        cascade="all, delete-orphan"
    )
    admin_profile = relationship(
        "Admin", back_populates="user", uselist=False,
        cascade="all, delete-orphan"
    )
    appointments_as_patient = relationship(
        "Appointment", back_populates="patient",
        foreign_keys="Appointment.patient_id"
    )
    reviews_written = relationship("Review", back_populates="patient")
    notifications = relationship("Notification", back_populates="user")

    def __repr__(self):
        return f"<User {self.id} {self.email} ({self.role})>"


class Psychologist(Base):
    """Extended professional profile for users with role='psychologist'."""

    __tablename__ = "psychologists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    specialty = Column(String(150), nullable=False, default="General Counseling")
    qualifications = Column(String(255), nullable=True)
    languages = Column(String(255), nullable=True)  # comma separated
    years_experience = Column(Integer, default=0)
    consultation_fee = Column(Float, default=0.0)
    bio = Column(Text, nullable=True)
    availability_json = Column(Text, nullable=True)  # JSON encoded weekly schedule
    is_approved = Column(Boolean, default=False)  # admin must approve
    average_rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)

    user = relationship("User", back_populates="psychologist_profile")
    appointments = relationship("Appointment", back_populates="psychologist")
    reviews = relationship("Review", back_populates="psychologist")

    def __repr__(self):
        return f"<Psychologist {self.id} specialty={self.specialty}>"


class Admin(Base):
    """Administrator profile for users with role='admin'."""

    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    access_level = Column(String(50), default="standard")

    user = relationship("User", back_populates="admin_profile")

    def __repr__(self):
        return f"<Admin {self.id} level={self.access_level}>"


class Appointment(Base):
    """A booked (or cancelled/completed) session between a patient and a
    psychologist."""

    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    psychologist_id = Column(Integer, ForeignKey("psychologists.id"), nullable=False)

    appointment_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    appointment_time = Column(String(5), nullable=False)   # HH:MM (24h)
    duration_minutes = Column(Integer, default=45)
    status = Column(
        Enum("pending", "confirmed", "completed", "cancelled", "rescheduled",
             name="appointment_status"),
        default="pending"
    )
    session_type = Column(String(20), default="video")  # video / chat / audio
    notes = Column(Text, nullable=True)  # psychologist's private session notes
    reason_for_visit = Column(Text, nullable=True)  # patient supplied
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship(
        "User", back_populates="appointments_as_patient",
        foreign_keys=[patient_id]
    )
    psychologist = relationship("Psychologist", back_populates="appointments")
    payment = relationship("Payment", back_populates="appointment", uselist=False)
    review = relationship("Review", back_populates="appointment", uselist=False)

    def __repr__(self):
        return f"<Appointment {self.id} {self.appointment_date} {self.status}>"


class Payment(Base):
    """Payment/invoice record for an appointment."""

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    payment_method = Column(String(30), default="card")
    status = Column(
        Enum("pending", "paid", "failed", "refunded", name="payment_status"),
        default="pending"
    )
    transaction_ref = Column(String(100), nullable=True)
    invoice_number = Column(String(50), nullable=True, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    appointment = relationship("Appointment", back_populates="payment")

    def __repr__(self):
        return f"<Payment {self.id} amount={self.amount} status={self.status}>"


class Review(Base):
    """A patient's rating/review of a psychologist tied to a completed
    appointment."""

    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), unique=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    psychologist_id = Column(Integer, ForeignKey("psychologists.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    appointment = relationship("Appointment", back_populates="review")
    patient = relationship("User", back_populates="reviews_written")
    psychologist = relationship("Psychologist", back_populates="reviews")

    def __repr__(self):
        return f"<Review {self.id} rating={self.rating}>"


class Message(Base):
    """A single chat message between a patient and a psychologist."""

    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Message {self.id} from={self.sender_id} to={self.receiver_id}>"


class Notification(Base):
    """In-app notification for a user (appointment reminders, system
    messages, etc.)."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    category = Column(String(30), default="general")  # appointment/payment/system
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

    def __repr__(self):
        return f"<Notification {self.id} user={self.user_id}>"
