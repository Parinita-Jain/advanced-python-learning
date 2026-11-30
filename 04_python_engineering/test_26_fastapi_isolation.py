import pytest
from fastapi.testclient import TestClient
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load FastAPI application
api_path = Path(__file__).with_name("23_fastapi_employee_api.py")

spec = spec_from_file_location("employee_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)

app = api.app
client = TestClient(app)

# Access the original employee list
employees = api.emps


# Automatic fixture for test isolation
@pytest.fixture(autouse=True)
def reset_employees():
    employees.clear()
    yield
    employees.clear()


# Test 1: Employee list starts empty
def test_initial_employee_list():
    assert employees == []


# Test 2: Create an employee
def test_create_employee():
    employee_data = {
        "name": "Rahul",
        "age": 25,
        "department": "IT"
    }

    response = client.post("/EmployeeInput", json=employee_data)

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul"
    assert len(employees) == 1


# Test 3: Employee list is empty again
def test_employee_list_after_previous_test():
    assert employees == []

"""
Notice that the third test verifies that Rahul's record was cleared after the second test finished.
4. One important distinction
The fixture clears the Python list directly. It does not send an HTTP DELETE request. 
This is a test setup/cleanup technique, not an API operation.

Knowledge check: Why is it better for each PUT test to create 
its own employee rather than relying on a previous POST test?

A. It makes PUT execute faster.

B. It makes the test independent of execution order.

C. It prevents HTTP 200 responses.

D. It eliminates the need for fixtures.
"""

"""
Exactly! Each test should be independent of the order in which pytest executes it.

You've now learned an important professional testing principle: test isolation.
Project 26 — Completed concepts so far
You have covered:
1. Basic unit testing with assert
2. Test discovery and naming conventions
3. Testing failures and edge cases
4. pytest.raises()
5. Parametrization
6. Fixtures and fixture scopes
7. Setup and teardown using yield
8. FastAPI testing with TestClient
9. GET, POST, PUT, PATCH and DELETE
10. HTTP status codes 200, 404 and 422
11. Test isolation using autouse=True
Next: Project 27 — Mocking with unittest.mock
This is particularly important for your future RAG and Agentic AI projects.

Imagine your application calls:
- OpenAI or Gemini APIs
- A vector database such as ChromaDB
- An external document service
You don't want every unit test to make real API calls, consume tokens or depend on internet connectivity.

Mocking allows us to replace these external dependencies with controlled simulated responses.

We'll build a practical example involving an external API call, then progress to mocking LLM calls.

Shall we start Project 27?
"""

"""
Project 27 — Mocking with unittest.mock
We'll learn mocking through small practical projects, starting with an external API call and eventually moving to LLM API calls.
1. What is mocking?
Suppose your application calls an external API:

def get_weather(city):
    response = requests.get(
        f"https://api.example.com/weather/{city}"
    )
    return response.json()

When testing this function, you don't necessarily want to:
- Make a real internet request.
- Depend on the external API being available.
- Wait for the response.
- Consume API credits.
Instead, we can mock the external API and provide a fake response.
Without mocking
Your Python function

Real external API / Internet

With mocking
Your Python function

Mock object — provides a predefined response

2. Create your first project
Create:

04_python_engineering/27_mocking.py

Add:
"""