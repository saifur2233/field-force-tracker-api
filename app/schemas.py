from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

# Employee

class EmployeeCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    active: bool = True

class EmployeeOut(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    active: bool
    created_at: datetime

    model_config = {"from_attributes": True}

# Location

class LocationIn(BaseModel):
    employee_id: int
    lat: float
    lon: float
    recorded_at: Optional[datetime] = None
    accuracy: Optional[float] = None
    speed: Optional[float] = None
    heading: Optional[float] = None
    battery: Optional[int] = None

class LocationOut(BaseModel):
    id: int
    employee_id: int
    lat: float
    lon: float
    recorded_at: datetime
    accuracy: Optional[float]
    speed: Optional[float]
    heading: Optional[float]
    battery: Optional[int]

    model_config = {"from_attributes": True}

class LatestLocationOut(BaseModel):
    employee: EmployeeOut
    location: LocationOut | None
