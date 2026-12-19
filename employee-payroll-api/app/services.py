from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas


CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def commit_or_conflict(db: Session, detail: str):
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=detail) from error


def create_department(db: Session, payload: schemas.DepartmentCreate):
    department = models.Department(name=payload.name.strip())
    if not department.name:
        raise HTTPException(status_code=422, detail="Department name cannot be empty.")
    db.add(department)
    commit_or_conflict(db, "A department with this name already exists.")
    db.refresh(department)
    return department


def create_employee(db: Session, payload: schemas.EmployeeCreate):
    department = db.get(models.Department, payload.department_id)
    if department is None:
        raise HTTPException(status_code=404, detail="Department not found.")

    employee = models.Employee(
        employee_code=payload.employee_code.strip().upper(),
        full_name=payload.full_name.strip(),
        email=str(payload.email).lower(),
        department_id=payload.department_id,
        monthly_base_salary=money(payload.monthly_base_salary),
        is_active=True,
    )
    if not employee.employee_code or not employee.full_name:
        raise HTTPException(status_code=422, detail="Employee code and name are required.")

    db.add(employee)
    commit_or_conflict(db, "Employee code or email is already registered.")
    db.refresh(employee)
    return employee


def create_payroll(db: Session, payload: schemas.PayrollCreate):
    employee = db.get(models.Employee, payload.employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")
    if not employee.is_active:
        raise HTTPException(status_code=409, detail="Inactive employees cannot be processed.")

    base_salary = money(Decimal(employee.monthly_base_salary))
    allowances = money(payload.allowances)
    other_deductions = money(payload.other_deductions)
    rate = Decimal(payload.withholding_rate)

    gross_pay = money(base_salary + allowances)
    withholding_amount = money(gross_pay * rate)
    total_deductions = money(withholding_amount + other_deductions)
    net_pay = money(gross_pay - total_deductions)

    if net_pay < 0:
        raise HTTPException(
            status_code=422,
            detail="Total deductions cannot exceed gross pay.",
        )

    record = models.PayrollRecord(
        employee_id=employee.employee_id,
        period=payload.period,
        base_salary=base_salary,
        allowances=allowances,
        other_deductions=other_deductions,
        withholding_rate=rate,
        gross_pay=gross_pay,
        withholding_amount=withholding_amount,
        total_deductions=total_deductions,
        net_pay=net_pay,
        status="draft",
    )
    db.add(record)
    commit_or_conflict(db, "Payroll has already been generated for this employee and period.")
    db.refresh(record)
    return record


def transition_payroll(db: Session, payroll_id: int, target_status: str):
    record = db.get(models.PayrollRecord, payroll_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Payroll record not found.")

    allowed = {
        "draft": {"approved"},
        "approved": {"paid"},
        "paid": set(),
    }
    if target_status not in allowed.get(record.status, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Cannot change payroll status from {record.status} to {target_status}.",
        )

    record.status = target_status
    db.commit()
    db.refresh(record)
    return record
