from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, and_, func

from ..database import get_db
from ..models import Employee, LocationLog
from ..schemas import EmployeeCreate, EmployeeOut, LocationOut
from ..security import require_admin_api_key

router = APIRouter(prefix="/employees", tags=["employees"])

@router.post("", response_model=EmployeeOut, dependencies=[Depends(require_admin_api_key)])
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    emp = Employee(name=payload.name, phone=payload.phone, active=payload.active)
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp

@router.get("", response_model=List[EmployeeOut], dependencies=[Depends(require_admin_api_key)])
def list_employees(db: Session = Depends(get_db)):
    rows = db.execute(select(Employee).order_by(Employee.id.asc())).scalars().all()
    return rows

@router.get("/{employee_id}/current-location", response_model=LocationOut | None,
            dependencies=[Depends(require_admin_api_key)])
def current_location(employee_id: int, db: Session = Depends(get_db)):
    # latest by recorded_at
    row = db.execute(
        select(LocationLog)
        .where(LocationLog.employee_id == employee_id)
        .order_by(desc(LocationLog.recorded_at))
        .limit(1)
    ).scalar_one_or_none()
    return row

@router.get("/{employee_id}/locations", response_model=List[LocationOut],
            dependencies=[Depends(require_admin_api_key)])
def location_history(
    employee_id: int,
    start: Optional[datetime] = Query(None),
    end: Optional[datetime] = Query(None),
    limit: int = Query(200, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(LocationLog).where(LocationLog.employee_id == employee_id)
    if start:
        stmt = stmt.where(LocationLog.recorded_at >= start)
    if end:
        stmt = stmt.where(LocationLog.recorded_at < end)
    stmt = stmt.order_by(desc(LocationLog.recorded_at)).offset(offset).limit(limit)
    rows = db.execute(stmt).scalars().all()
    return rows
