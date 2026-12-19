from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Department(Base):
    __tablename__ = "departments"

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)


class Employee(Base):
    __tablename__ = "employees"
    __table_args__ = (
        CheckConstraint("monthly_base_salary >= 0", name="ck_employee_salary_nonnegative"),
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True)
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.department_id", ondelete="RESTRICT"),
        nullable=False,
    )
    monthly_base_salary: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class PayrollRecord(Base):
    __tablename__ = "payroll_records"
    __table_args__ = (
        UniqueConstraint("employee_id", "period", name="uq_employee_payroll_period"),
        CheckConstraint("base_salary >= 0", name="ck_payroll_base_nonnegative"),
        CheckConstraint("allowances >= 0", name="ck_payroll_allowances_nonnegative"),
        CheckConstraint("other_deductions >= 0", name="ck_payroll_deductions_nonnegative"),
        CheckConstraint("withholding_rate >= 0 AND withholding_rate <= 1", name="ck_payroll_rate_range"),
        CheckConstraint("gross_pay >= 0 AND net_pay >= 0", name="ck_payroll_amounts_nonnegative"),
    )

    payroll_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.employee_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    period: Mapped[str] = mapped_column(String(7), nullable=False, index=True)
    base_salary: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    allowances: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    other_deductions: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    withholding_rate: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False, default=0)
    gross_pay: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    withholding_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    total_deductions: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    net_pay: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
