"""
Integrating Logging with FastAPI.

This is particularly relevant to your GenAI engineering journey. We'll learn how to record API activity, errors and exceptions in a real application.

We'll create a separate practice file so your completed Project 23 remains unchanged.
"""

import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# =====================================
# 1. LOGGING CONFIGURATION
# =====================================

logging.basicConfig(
    filename="fastapi_employee.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True
)

logger = logging.getLogger("EmployeeAPI")


# =====================================
# 2. FASTAPI APPLICATION
# =====================================

app = FastAPI(title="Employee API with Logging")


# =====================================
# 3. PYDANTIC MODEL
# =====================================

class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    age: int = Field(ge=18, le=60)
    department: str


employees = []


# =====================================
# 4. HOME ENDPOINT
# =====================================

@app.get("/")
def home():

    logger.info("Home endpoint accessed")

    return {"message": "Employee API is running"}


# =====================================
# 5. CREATE EMPLOYEE
# =====================================

@app.post("/employees")
def create_employee(employee: EmployeeCreate):

    logger.info("Employee creation requested: %s", employee.name)

    new_employee = employee.model_dump()
    new_employee["id"] = len(employees) + 1

    employees.append(new_employee)

    logger.info(
        "Employee created successfully. Employee ID: %d",
        new_employee["id"]
    )

    return new_employee


# =====================================
# 6. GET ALL EMPLOYEES
# =====================================

@app.get("/employees")
def get_employees():

    logger.info("Fetching all employees")

    return employees


# =====================================
# 7. GET EMPLOYEE BY ID
# =====================================

@app.get("/employees/{employee_id}")
def get_employee(employee_id: int):

    logger.info("Searching for employee ID: %d", employee_id)

    for employee in employees:

        if employee["id"] == employee_id:

            logger.info("Employee found: %d", employee_id)

            return employee

    logger.warning("Employee not found: %d", employee_id)

    raise HTTPException(
        status_code=404,
        detail="Employee not found"
    )


# =====================================
# 8. DEMONSTRATE EXCEPTION LOGGING
# =====================================

@app.get("/test-error")
def test_error():

    try:
        result = 10 / 0
        return {"result": result}

    except ZeroDivisionError:

        logger.exception("Unexpected calculation error")

        raise HTTPException(
            status_code=500,
            detail="Internal calculation error"
        )

"""
3. Run the application
From your project root:
uv run uvicorn 04_python_engineering.25_fastapi_logging:app --reload --port 8002


Open Swagger:

http://127.0.0.1:8002/docs
4. Test these endpoints
Endpoint	Action	Expected result
GET /	Access home	HTTP 200
POST /employees	Create employee	HTTP 200
GET /employees	Fetch all	HTTP 200
GET /employees/1	Find employee	HTTP 200
GET /employees/100	Find nonexistent employee	HTTP 404
GET /test-error	Generate an exception	HTTP 500

For POST, use:
{
  "name": "Rahul",
  "age": 25,
  "department": "IT"
}


5. Inspect the log file
After testing, open:

fastapi_employee.log

You should see entries similar to:
INFO | EmployeeAPI | Home endpoint accessed
INFO | EmployeeAPI | Employee creation requested: Rahul
INFO | EmployeeAPI | Employee created successfully. Employee ID: 1
INFO | EmployeeAPI | Fetching all employees
INFO | EmployeeAPI | Searching for employee ID: 1
INFO | EmployeeAPI | Employee found: 1
WARNING | EmployeeAPI | Employee not found: 100
ERROR | EmployeeAPI | Unexpected calculation error


The actual log entries also include timestamps and exception traceback details.
6. Important concepts
Notice these three things:

A. Named logger
logger = logging.getLogger("EmployeeAPI")



Instead of using the root logger, we created a dedicated logger for our application.

B. Dynamic logging
logger.info("Employee creation requested: %s", employee.name)



We can record dynamic values such as employee names and IDs.

C. Exception logging
logger.exception("Unexpected calculation error")



This records the exception message and traceback.

One important distinction: FastAPI also generates its own HTTP access logs through Uvicorn. Our custom logger records application-level events.
"""

"""
Exactly.
- logger.warning() records the event in the log file. It does not generate an HTTP response.
- raise HTTPException(status_code=404, ...) tells FastAPI to return an HTTP 404 Not Found response.
The two operations serve different purposes: logging records what happened; HTTPException communicates the error to the API client.
Project 25 — Logging: Completed
You've covered:
1. Logging levels and formatting
2. Logging to files
3. Exception logging and tracebacks
4. Lazy variable formatting
5. Loggers and handlers
6. Rotating and timed log files
7. Integrating logging with FastAPI
Next, we'll move to Project 26 — Unit Testing with pytest, where you'll learn how to test Python functions and APIs systematically.
"""