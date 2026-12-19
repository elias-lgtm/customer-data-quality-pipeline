from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    department_id: int
    name: str


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=30)
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    department_id: int
    monthly_base_salary: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    employee_code: str
    full_name: str
    email: str
    department_id: int
    monthly_base_salary: Decimal
    is_active: bool


class EmployeeStatusUpdate(BaseModel):
    is_active: bool


class PayrollCreate(BaseModel):
    employee_id: int
    period: str = Field(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")
    allowances: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    other_deductions: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    withholding_rate: Decimal = Field(default=Decimal("0.00"), ge=0, le=1, max_digits=5, decimal_places=4)


class PayrollRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payroll_id: int
    employee_id: int
    period: str
    base_salary: Decimal
    allowances: Decimal
    other_deductions: Decimal
    withholding_rate: Decimal
    gross_pay: Decimal
    withholding_amount: Decimal
    total_deductions: Decimal
    net_pay: Decimal
    status: str
