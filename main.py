from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Jane Doe"])
    email: EmailStr = Field(..., examples=["jane.doe@example.com"])
    department: str = Field(..., min_length=1, max_length=100, examples=["Engineering"])
    salary: float = Field(..., gt=0, examples=[75000.0])


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=100)
    salary: Optional[float] = Field(None, gt=0)


class Employee(EmployeeBase):
    id: int


app = FastAPI(
    title="Employee Management API",
    description="A CRUD REST API for managing employees, built with FastAPI.",
    version="1.0.0",
)

employees: Dict[int, Employee] = {}
next_id: int = 1


@app.post("/employees", response_model=Employee, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate) -> Employee:
    """Add a new employee."""
    global next_id
    new_employee = Employee(id=next_id, **employee.model_dump())
    employees[next_id] = new_employee
    next_id += 1
    return new_employee


@app.get("/employees", response_model=List[Employee])
def list_employees() -> List[Employee]:
    """Retrieve all employees."""
    return list(employees.values())


@app.get("/employees/{employee_id}", response_model=Employee)
def get_employee(employee_id: int) -> Employee:
    """Retrieve a single employee by ID."""
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    return employee


@app.put("/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, update: EmployeeUpdate) -> Employee:
    """Update an existing employee (partial updates supported)."""
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    updated_data = employee.model_dump()
    updated_data.update(update.model_dump(exclude_unset=True))
    updated_employee = Employee(**updated_data)
    employees[employee_id] = updated_employee
    return updated_employee


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int) -> None:
    """Delete an employee by ID."""
    if employee_id not in employees:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    del employees[employee_id]
