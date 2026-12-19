CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    employee_code TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    department_id INTEGER NOT NULL REFERENCES departments(department_id) ON DELETE RESTRICT,
    monthly_base_salary NUMERIC(12, 2) NOT NULL CHECK (monthly_base_salary >= 0),
    is_active BOOLEAN NOT NULL DEFAULT 1
);

CREATE TABLE payroll_records (
    payroll_id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE RESTRICT,
    period TEXT NOT NULL,
    base_salary NUMERIC(12, 2) NOT NULL CHECK (base_salary >= 0),
    allowances NUMERIC(12, 2) NOT NULL CHECK (allowances >= 0),
    other_deductions NUMERIC(12, 2) NOT NULL CHECK (other_deductions >= 0),
    withholding_rate NUMERIC(5, 4) NOT NULL CHECK (withholding_rate >= 0 AND withholding_rate <= 1),
    gross_pay NUMERIC(12, 2) NOT NULL,
    withholding_amount NUMERIC(12, 2) NOT NULL,
    total_deductions NUMERIC(12, 2) NOT NULL,
    net_pay NUMERIC(12, 2) NOT NULL CHECK (net_pay >= 0),
    status TEXT NOT NULL CHECK (status IN ('draft', 'approved', 'paid')),
    UNIQUE (employee_id, period)
);
