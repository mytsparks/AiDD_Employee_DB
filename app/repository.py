from typing import Iterable, Optional, Sequence, Dict, Any, Tuple, List

from .db import get_connection


# Departments
def list_departments() -> Iterable[dict]:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT id, name FROM departments ORDER BY name")
        rows = cursor.fetchall()
        return [dict(r) for r in rows]


def create_department(name: str) -> int:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("INSERT INTO departments(name) VALUES (?)", (name,))
        connection.commit()
        return int(cursor.lastrowid)


# Employees
def list_employees() -> Iterable[dict]:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT e.id, e.name, e.salary, e.hire_date, d.name AS department, e.department_id
            FROM employees e
            LEFT JOIN departments d ON d.id = e.department_id
            ORDER BY e.id
            """
        )
        rows = cursor.fetchall()
        return [dict(r) for r in rows]


def list_employees_filtered(
    name_query: Optional[str] = None,
    department_id: Optional[int] = None,
    min_salary: Optional[float] = None,
    max_salary: Optional[float] = None,
    hired_after: Optional[str] = None,
    hired_before: Optional[str] = None,
) -> List[Dict[str, Any]]:
    sql = [
        "SELECT e.id, e.name, e.salary, e.hire_date, d.name AS department, e.department_id",
        "FROM employees e",
        "LEFT JOIN departments d ON d.id = e.department_id",
        "WHERE 1=1",
    ]
    params: List[Any] = []
    if name_query:
        sql.append("AND e.name LIKE ?")
        params.append(f"%{name_query}%")
    if department_id:
        sql.append("AND e.department_id = ?")
        params.append(department_id)
    if min_salary is not None:
        sql.append("AND e.salary >= ?")
        params.append(min_salary)
    if max_salary is not None:
        sql.append("AND e.salary <= ?")
        params.append(max_salary)
    if hired_after:
        sql.append("AND date(e.hire_date) >= date(?)")
        params.append(hired_after)
    if hired_before:
        sql.append("AND date(e.hire_date) <= date(?)")
        params.append(hired_before)
    sql.append("ORDER BY e.id")
    query = "\n".join(sql)
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(r) for r in rows]


def stats_summary() -> Dict[str, Any]:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM employees")
        total = int(cursor.fetchone()[0])

        cursor.execute("SELECT COUNT(*) FROM employees WHERE salary >= 65000")
        over_65k = int(cursor.fetchone()[0])

        cursor.execute(
            """
            SELECT COALESCE(d.name, 'Unassigned') AS department, COUNT(*) AS cnt
            FROM employees e
            LEFT JOIN departments d ON d.id = e.department_id
            GROUP BY department
            ORDER BY cnt DESC, department
            """
        )
        by_department = [dict(r) for r in cursor.fetchall()]

        cursor.execute(
            """
            SELECT strftime('%Y', hire_date) AS year, COUNT(*) AS cnt
            FROM employees
            WHERE hire_date IS NOT NULL
            GROUP BY year
            ORDER BY year
            """
        )
        hires_by_year = [dict(r) for r in cursor.fetchall()]

        return {
            'total': total,
            'over_65k': over_65k,
            'by_department': by_department,
            'hires_by_year': hires_by_year,
        }


def get_employee(employee_id: int) -> Optional[dict]:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, name, department_id, salary, hire_date FROM employees WHERE id = ?",
            (employee_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def create_employee(name: str, department_id: Optional[int], salary: Optional[float], hire_date: Optional[str]) -> int:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO employees(name, department_id, salary, hire_date) VALUES(?, ?, ?, ?)",
            (name, department_id, salary, hire_date),
        )
        connection.commit()
        return int(cursor.lastrowid)


def update_employee(employee_id: int, name: str, department_id: Optional[int], salary: Optional[float], hire_date: Optional[str]) -> None:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE employees
            SET name = ?, department_id = ?, salary = ?, hire_date = ?
            WHERE id = ?
            """,
            (name, department_id, salary, hire_date, employee_id),
        )
        connection.commit()


def delete_employee(employee_id: int) -> None:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
        connection.commit()


