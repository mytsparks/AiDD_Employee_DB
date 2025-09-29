from typing import Optional

from flask import Blueprint, render_template, request, redirect, url_for, flash

from .repository import (
    list_employees,
    list_employees_filtered,
    get_employee,
    create_employee as repo_create_employee,
    update_employee as repo_update_employee,
    delete_employee as repo_delete_employee,
    list_departments,
    stats_summary,
    create_department as repo_create_department,
)


employees_bp = Blueprint('employees', __name__)


@employees_bp.route('/')
def index():
    name_query = request.args.get('q', '').strip() or None
    department_id_raw = request.args.get('department_id', '').strip()
    min_salary_raw = request.args.get('min_salary', '').strip()
    max_salary_raw = request.args.get('max_salary', '').strip()
    hired_after = request.args.get('hired_after', '').strip() or None
    hired_before = request.args.get('hired_before', '').strip() or None

    department_id = int(department_id_raw) if department_id_raw else None
    min_salary = float(min_salary_raw) if min_salary_raw else None
    max_salary = float(max_salary_raw) if max_salary_raw else None

    employees = list_employees_filtered(
        name_query=name_query,
        department_id=department_id,
        min_salary=min_salary,
        max_salary=max_salary,
        hired_after=hired_after,
        hired_before=hired_before,
    )

    departments = list_departments()
    stats = stats_summary()
    return render_template(
        'employees/index.html',
        employees=employees,
        departments=departments,
        stats=stats,
        filters={
            'q': name_query or '',
            'department_id': department_id,
            'min_salary': min_salary_raw,
            'max_salary': max_salary_raw,
            'hired_after': hired_after or '',
            'hired_before': hired_before or '',
        },
    )


@employees_bp.route('/employees/new', methods=['GET', 'POST'])
def create_employee():
    if request.method == 'POST':
        name: str = request.form.get('name', '').strip()
        salary_raw: str = request.form.get('salary', '').strip()
        department_id_raw: str = request.form.get('department_id', '').strip()
        hire_date: Optional[str] = request.form.get('hire_date', '').strip() or None

        salary: Optional[float] = float(salary_raw) if salary_raw else None
        department_id: Optional[int] = int(department_id_raw) if department_id_raw else None

        repo_create_employee(name, department_id, salary, hire_date)
        return redirect(url_for('employees.index'))

    departments = list_departments()
    return render_template('employees/new.html', departments=departments)


@employees_bp.route('/employees/<int:employee_id>/edit', methods=['GET', 'POST'])
def edit_employee(employee_id: int):
    if request.method == 'POST':
        name: str = request.form.get('name', '').strip()
        salary_raw: str = request.form.get('salary', '').strip()
        department_id_raw: str = request.form.get('department_id', '').strip()
        hire_date: Optional[str] = request.form.get('hire_date', '').strip() or None

        salary: Optional[float] = float(salary_raw) if salary_raw else None
        department_id: Optional[int] = int(department_id_raw) if department_id_raw else None

        repo_update_employee(employee_id, name, department_id, salary, hire_date)
        return redirect(url_for('employees.index'))

    departments = list_departments()
    employee = get_employee(employee_id)
    return render_template('employees/edit.html', employee=employee, departments=departments)


@employees_bp.route('/employees/<int:employee_id>/delete', methods=['POST'])
def delete_employee(employee_id: int):
    repo_delete_employee(employee_id)
    return redirect(url_for('employees.index'))


@employees_bp.route('/departments/new', methods=['GET', 'POST'])
def create_department():
    if request.method == 'POST':
        name: str = request.form.get('name', '').strip()
        repo_create_department(name)
        return redirect(url_for('employees.index'))
    return render_template('departments/new.html')


