from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from . import models, schemas, services
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Employee Payroll API",
    description="Employee, department, and payroll-period management with configurable calculations.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["General"])
def root():
    return {"message": "Employee Payroll API", "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["General"])
def health():
    return {"status": "ok"}


@app.post(
    "/departments",
    response_model=schemas.DepartmentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Departments"],
)
def add_department(payload: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    return services.create_department(db, payload)


@app.get("/departments", response_model=list[schemas.DepartmentRead], tags=["Departments"])
def list_departments(db: Session = Depends(get_db)):
    return db.query(models.Department).order_by(models.Department.name).all()


@app.post(
    "/employees",
    response_model=schemas.EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Employees"],
)
def add_employee(payload: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    return services.create_employee(db, payload)


@app.get("/employees", response_model=list[schemas.EmployeeRead], tags=["Employees"])
def list_employees(
    active_only: bool = True,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(models.Employee)
    if active_only:
        query = query.filter(models.Employee.is_active.is_(True))
    return query.order_by(models.Employee.employee_code).offset(skip).limit(limit).all()


@app.get(
    "/employees/{employee_id}",
    response_model=schemas.EmployeeRead,
    tags=["Employees"],
)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.get(models.Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return employee


@app.patch(
    "/employees/{employee_id}/status",
    response_model=schemas.EmployeeRead,
    tags=["Employees"],
)
def update_employee_status(
    employee_id: int,
    payload: schemas.EmployeeStatusUpdate,
    db: Session = Depends(get_db),
):
    employee = db.get(models.Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")
    employee.is_active = payload.is_active
    db.commit()
    db.refresh(employee)
    return employee


@app.post(
    "/payroll",
    response_model=schemas.PayrollRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Payroll"],
)
def generate_payroll(payload: schemas.PayrollCreate, db: Session = Depends(get_db)):
    return services.create_payroll(db, payload)


@app.get("/payroll", response_model=list[schemas.PayrollRead], tags=["Payroll"])
def list_payroll(
    period: str | None = Query(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    employee_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
):
    query = db.query(models.PayrollRecord)
    if period:
        query = query.filter(models.PayrollRecord.period == period)
    if employee_id:
        query = query.filter(models.PayrollRecord.employee_id == employee_id)
    return query.order_by(models.PayrollRecord.period.desc(), models.PayrollRecord.employee_id).all()


@app.get(
    "/payroll/{payroll_id}",
    response_model=schemas.PayrollRead,
    tags=["Payroll"],
)
def get_payroll(payroll_id: int, db: Session = Depends(get_db)):
    record = db.get(models.PayrollRecord, payroll_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Payroll record not found.")
    return record


@app.post(
    "/payroll/{payroll_id}/approve",
    response_model=schemas.PayrollRead,
    tags=["Payroll"],
)
def approve_payroll(payroll_id: int, db: Session = Depends(get_db)):
    return services.transition_payroll(db, payroll_id, "approved")


@app.post(
    "/payroll/{payroll_id}/mark-paid",
    response_model=schemas.PayrollRead,
    tags=["Payroll"],
)
def mark_payroll_paid(payroll_id: int, db: Session = Depends(get_db)):
    return services.transition_payroll(db, payroll_id, "paid")
