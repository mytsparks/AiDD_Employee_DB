"""
MCP-facing safe database functions.

These functions are parameterized, restrict access to known tables/columns,
and return plain Python types for easy serialization.
"""

from typing import Dict, Iterable, List, Literal, Optional

from .repository import (
    list_employees,
    get_employee,
    create_employee,
    update_employee,
    delete_employee,
    list_departments,
    create_department,
)


EmployeeField = Literal['id', 'name', 'department_id', 'salary', 'hire_date']


def mcp_list_employees(fields: Optional[List[EmployeeField]] = None) -> List[Dict]:
    rows = list_employees()
    if not fields:
        return list(rows)
    field_set = set(fields)
    return [{k: v for k, v in row.items() if k in field_set} for row in rows]


def mcp_get_employee(employee_id: int) -> Optional[Dict]:
    return get_employee(employee_id)


def mcp_create_employee(payload: Dict) -> int:
    name = str(payload.get('name', '')).strip()
    department_id = payload.get('department_id')
    salary = payload.get('salary')
    hire_date = payload.get('hire_date')
    return create_employee(name, department_id, salary, hire_date)


def mcp_update_employee(employee_id: int, payload: Dict) -> None:
    existing = get_employee(employee_id)
    if not existing:
        return
    name = str(payload.get('name', existing['name'])).strip()
    department_id = payload.get('department_id', existing['department_id'])
    salary = payload.get('salary', existing['salary'])
    hire_date = payload.get('hire_date', existing['hire_date'])
    update_employee(employee_id, name, department_id, salary, hire_date)


def mcp_delete_employee(employee_id: int) -> None:
    delete_employee(employee_id)


def mcp_list_departments() -> List[Dict]:
    return list(list_departments())


def mcp_create_department(name: str) -> int:
    return create_department(name)


