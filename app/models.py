from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, ForeignKey,
    func, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from .database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(32), unique=True, nullable=True)
    active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    locations = relationship("LocationLog", back_populates="employee", cascade="all, delete-orphan")

class LocationLog(Base):
    __tablename__ = "location_logs"

    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    accuracy = Column(Float, nullable=True)   # meters
    speed = Column(Float, nullable=True)      # m/s
    heading = Column(Float, nullable=True)    # degrees
    battery = Column(Integer, nullable=True)  # percent 0-100
    recorded_at = Column(DateTime(timezone=True), nullable=False)  # device time in UTC
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employee = relationship("Employee", back_populates="locations")

    __table_args__ = (
        Index("ix_location_employee_time", "employee_id", "recorded_at"),
        UniqueConstraint("employee_id", "recorded_at", name="uq_emp_time"),  # dedupe same-timestamp pings
    )
