from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_

from ..database import get_db
from ..models import Employee, LocationLog
from ..schemas import LocationIn, LocationOut, LatestLocationOut, EmployeeOut
from ..security import require_api_key, require_admin_api_key

router = APIRouter(prefix="/locations", tags=["locations"])

def _ensure_lat_lon(lat: float, lon: float):
    if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
        raise HTTPException(status_code=422, detail="Invalid lat/lon range")

@router.post("", response_model=LocationOut, dependencies=[Depends(require_api_key)])
def create_location(payload: LocationIn, db: Session = Depends(get_db)):
    # Validate employee exists
    emp = db.get(Employee, payload.employee_id)
    if not emp or not emp.active:
        raise HTTPException(status_code=404, detail="Employee not found or inactive")

    # Validate coordinates
    _ensure_lat_lon(payload.lat, payload.lon)

    # recorded_at default: now UTC
    rec_at = payload.recorded_at
    if rec_at is None:
        rec_at = datetime.now(timezone.utc)
    elif rec_at.tzinfo is None:
        # treat naive as UTC for simplicity
        rec_at = rec_at.replace(tzinfo=timezone.utc)

    # OPTIONAL: dedupe if same timestamp already stored
    existing = db.execute(
        select(LocationLog)
        .where(LocationLog.employee_id == payload.employee_id)
        .where(LocationLog.recorded_at == rec_at)
        .limit(1)
    ).scalar_one_or_none()
    if existing:
        return existing  # idempotent

    loc = LocationLog(
        employee_id=payload.employee_id,
        lat=payload.lat,
        lon=payload.lon,
        accuracy=payload.accuracy,
        speed=payload.speed,
        heading=payload.heading,
        battery=payload.battery,
        recorded_at=rec_at,
    )
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc

@router.get("/latest", response_model=List[LatestLocationOut], dependencies=[Depends(require_admin_api_key)])
def latest_per_employee(db: Session = Depends(get_db)):
    # subquery: the max recorded_at per employee
    subq = (
        select(LocationLog.employee_id, func.max(LocationLog.recorded_at).label("max_time"))
        .group_by(LocationLog.employee_id)
        .subquery()
    )

    latest = db.execute(
        select(LocationLog).join(
            subq,
            and_(
                LocationLog.employee_id == subq.c.employee_id,
                LocationLog.recorded_at == subq.c.max_time,
            ),
        )
    ).scalars().all()

    # build response with employee objects
    results = []
    for loc in latest:
        results.append({
            "employee": db.get(Employee, loc.employee_id),
            "location": loc
        })

    # also include employees who have NO location yet (location=None)
    with_no_locations = db.execute(
        select(Employee).where(Employee.id.not_in([l.employee_id for l in latest]))
    ).scalars().all()
    for emp in with_no_locations:
        results.append({"employee": emp, "location": None})

    return results
