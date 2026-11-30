"""
Testing FastAPI endpoints with pytest
Now we'll test your existing Employee Management API without manually opening Swagger.

We'll use FastAPI TestClient, which simulates HTTP requests directly against your application.
Step 1. Install the required dependency
From your project root:
uv add httpx


FastAPI's TestClient uses HTTPX for making test requests.
Step 2. Create a test file
Create:

04_python_engineering/test_23_fastapi_employee_api.py

We'll use your existing API file:

04_python_engineering/23_fastapi_employee_api.py

Add this code:

The import statement is now correct. 
The remaining error is that Python still cannot locate the 04_python_engineering package.

Rather than spending more time troubleshooting package imports, 
let's use a simpler and more reliable approach: load the API directly from its file path. This also avoids changing your folder structure.
Step 1. Replace the import section
In 04_python_engineering/test_23_fastapi_employee_api.py, replace the first few lines with:
"""
r"""
from fastapi.testclient import TestClient

from importlib import import_module

api = import_module("04_python_engineering.23_fastapi_employee_api")


app = api.app
client = TestClient(app)

Why this approach?
Previous approach	New approach
import_module()	spec_from_file_location()
Requires package discovery	Loads directly from file path
Depends on package import setup	Uses the test file's own directory

Path(__file__).with_name(...) automatically locates the API file in the same directory as your test file.

Try this approach and share the output. Once it works, we'll continue with 
POST, PUT, PATCH and DELETE testing.

1. What did we learn?
You have now used:
- TestClient(app) — creates a test client for your FastAPI application.
- client.get("/") — simulates an HTTP GET request.
- response.status_code — checks the HTTP status.
- response.json() — retrieves the response body.
- assert — verifies expected behaviour.
You also learned to load a Python module directly from its file path using spec_from_file_location().
2. About the warning
Your output contains:
StarletteDeprecationWarning:
Using httpx with starlette.testclient is deprecated;
install httpx2 instead.


This is a dependency compatibility warning, not a test failure. Your tests are working. We can investigate the warning separately rather than changing dependencies unnecessarily.

Next: Testing POST endpoint
Let's test employee creation.

Add this test to test_23_fastapi_employee_api.py:

This code dynamically imports a Python file whose filename starts with a number (23_fastapi_employee_api.py), which standard import statements cannot handle.
Normally, you would write import 23_fastapi_employee_api, but Python raises a SyntaxError because module names cannot start with digits. This snippet uses Python's pathlib and importlib.util tools to bypass that rule and load your FastAPI file inside your test script.
Here is what each line does:
• api_path = Path(__file__).with_name("23_fastapi_employee_api.py"): Finds the exact folder where your current test file (__file__) lives and builds the full file path to 23_fastapi_employee_api.py right next to it.
• spec = spec_from_file_location("employee_api", api_path): Creates a blueprint ("specification") telling Python how to load that specific file and assigns it an internal module name ("employee_api").
• api = module_from_spec(spec): Creates an empty, unexecuted module object in memory based on that blueprint and stores it in the variable api.
• spec.loader.exec_module(api): Actually runs the code inside 23_fastapi_employee_api.py to populate the api module. Afterward, your test file can access your FastAPI app via api.app or your list via api.emps.

"""

from fastapi.testclient import TestClient
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import pytest

api_path = Path(__file__).with_name("23_fastapi_employee_api.py")

spec = spec_from_file_location("employee_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)

app = api.app
client = TestClient(app)

employees = api.emps

@pytest.fixture(autouse=True)
def reset_employees():
    employees.clear()
    yield
    employees.clear()

def test_home():
    response = client.get("/")

    assert response.status_code == 200


def test_get_all_employees():
    response = client.get("/All_employees")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_employee():
    employee_data = {
        "name": "Rahul",
        "age": 25,
        "department": "IT"
    }

    response = client.post("/EmployeeInput", json=employee_data)

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul"
    assert response.json()["department"] == "IT"

def test_employee_not_found():
    response = client.get("/employeesHTTPException/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Employee not found"

def test_invalid_employee_age():
    employee_data={
        "name":"Rahul",
        "age":15,
        "department":"IT"
    }
    response= client.post("/EmployeeInput",json=employee_data)
    assert response.status_code==422

def test_update_employee():
    employee_data = {
        "name": "Rahul",
        "age": 30,
        "department": "Finance"
    }

    response = client.put(
        "/UpdateByPutEmployees/1",
        json=employee_data
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul"
    assert response.json()["department"] == "Finance"

def test_patch_employee():
    response=client.patch("/UpdateByPatchEmployees/1",
                          json={"department":"HR"})
    assert response.status_code == 200
    assert response.json()["department"]=="HR"
    assert response.json()["name"] == "Rahul"

def test_delete_employee():
    response=client.delete("/DeleteEmployee/1")

    assert response.status_code==200
    assert response.json()["message"]=="Employee deleted successfully"

    # Verify employee no longer exists
    response=client.get("/employeesHTTPException/1")
    assert response.status_code==404
    assert response.json()["detail"]=="Employee not found"
"""
list is written there to verify that the API returns a JSON array (which Python converts into a list), 
matching your emps = [] storage.
Here is what that line is doing step by step:
• response.json(): Takes the raw text response from your /All_employees endpoint and 
converts it back into a Python data structure.
• isinstance(..., list): Checks the data type of that converted response. 
Since your /All_employees endpoint returns emps (which you initialized as emps = []), 
the test expects the API to return a list of employees (even if it's currently empty []).
• assert: Makes the test pass if the result is True (it is a list), and fail if the endpoint 
accidentally returned something else—like a single dictionary {} or an error string.
"""

"""
Why use import_module()?

Your API filename begins with 23_. Python's ordinary import statement cannot directly import a module with a name starting with a digit. import_module() handles this.
Step 3. Run the tests
From your project root:
"""

r"""
Why use import_module()?

Your API filename begins with 23_. Python's ordinary import statement 
cannot directly import a module with a name starting with a digit. import_module() handles this.
Step 3. Run the tests
From your project root:
uv run pytest -v test_23_fastapi_employee_api.py

if above gives error--
The error is straightforward: pytest cannot find the test file at the location from which you're running the command.

Your test file is inside 04_python_engineering, but your command looks for it in the project root.
Step 1. Run the correct command
From your project root, execute:
uv run pytest -v .\04_python_engineering\test_23_fastapi_employee_api.py

Remember: When running pytest, the path to the test file must be relative 
to your current working directory (unless you use an absolute path).

Step 2. Check your folder structure
Make sure you have both files:
04_python_engineering/
│
├── 23_fastapi_employee_api.py
└── test_23_fastapi_employee_api.py


Step 3. Expected result
You should see two tests collected:
test_home PASSED
test_get_all_employees PASSED

2 passed


Expected result:
- test_home — PASSED
- test_get_all_employees — PASSED
You don't need to start Uvicorn separately. TestClient calls the application directly.
"""

"""
Step 4. Understand the response
Consider:
response = client.get("/")



The response object contains several useful properties:
Property	Meaning
response.status_code	HTTP status code
response.json()	Response body as Python data
response.text	Response body as text
response.headers	HTTP response headers

For example, response.json() might return:
{"message": "Hello Employees"}



The exact response should match your existing home endpoint.

4. Important learning
Return from FastAPI	response.json() produces
return {"name": "Rahul"}	Python dictionary
return ["Rahul", "Priya"]	Python list
return "Employee Added"	Python string
return 100	Python integer

Your Pydantic model requires:
age: int = Field(ge=18, le=60)



This means:
- Minimum age: 18
- Maximum age: 60
If the user sends age 15, Pydantic validation fails before your endpoint function executes.

FastAPI automatically returns HTTP 422.
Quick distinction
HTTP status	Meaning
200	Request successful
400	Bad request
404	Requested resource not found
422	Request data failed validation

Operation	Purpose	Example
PUT	Full resource update	Update name, age and department together
PATCH	Partial resource update	Update only department, leaving other fields unchanged
DELETE	Remove a resource	Delete employee ID 1
"""
"""
Progress so far
Area	Concepts covered
Basic testing	assert, test discovery, test failures
Edge cases	pytest.raises()
Parametrization	@pytest.mark.parametrize, nullcontext()
Fixtures	@pytest.fixture, scopes, yield, teardown
FastAPI testing	TestClient, GET, POST, PUT, PATCH, DELETE
HTTP validation	200, 404, 422

The one warning is the existing Starlette/HTTPX deprecation warning. It doesn't affect your eight passing tests.
"""

"""
Progress so far
Area	Concepts covered
Basic testing	assert, test discovery, test failures
Edge cases	pytest.raises()
Parametrization	@pytest.mark.parametrize, nullcontext()
Fixtures	@pytest.fixture, scopes, yield, teardown
FastAPI testing	TestClient, GET, POST, PUT, PATCH, DELETE
HTTP validation	200, 404, 422

Next concept: Test isolation
This is particularly important.

Currently, your API stores employees in a global list:
employees = []



Tests can affect one another because they share this list.

For example:
- Test 1 creates Rahul.
- Test 2 expects an empty employee list.
- Test 2 may fail because Rahul is still there.
We need to learn how to isolate tests so each test starts with a predictable state.

Test isolation ensures that each test runs with a predictable starting state.
Example
Suppose your application has:
employees = []



Test 1 creates an employee:
def test_create_employee():    
    employees.append({"name": "Rahul"})



Test 2 expects an empty list:
def test_empty_employee_list():    
    assert employees == []



If Test 1 runs first, Test 2 fails because Rahul is still in the list.
How do we solve this?
We can use a fixture with yield to reset the employee list after each test.

For example:

@pytest.fixture(autouse=True)
def reset_employees():
    employees.clear()
    yield
    employees.clear()

- autouse=True: Automatically applies the fixture to every test using that fixture's scope.
- Before yield: Clears existing employee data.
- After yield: Clears data created during the test.
Important: This assumes the fixture can access the same employees list used by the API.

What does autouse=True do in a pytest fixture?
B. Automatically executes the fixture for tests within its scope.
autouse=True means pytest automatically executes the fixture for every test within its scope, 
even if the test doesn't explicitly request it as an argument.

This code automatically empties your employees list before and after every single test function so that each test starts with a clean slate.
Because your FastAPI app stores data in a global in-memory list (emps / employees), adding an employee in test_create_employee would normally leave that data sitting in memory during test_get_all_employees, causing tests to interfere with one another.
Here is how each part works:
• @pytest.fixture(autouse=True): Tells pytest to run this helper function automatically for every test in your file—you don't have to manually pass reset_employees as an argument to each test function.
• First employees.clear(): Runs before a test starts, wiping out any leftover data so the test starts with an empty list [].
• yield: Pauses the fixture and hands control over to run your actual test function (e.g., test_get_all_employees()).
• Second employees.clear(): Runs after the test finishes (even if the test fails), cleaning up any data created during that test.

In test_23_fastapi_employee_api.py, you already have:
api = module_from_spec(spec)spec.loader.exec_module(api)app = api.appclient = TestClient(app)



Add:
employees = api.emps



Important: Check your API file's actual list variable name. If it is employees rather than emps, use employees = api.employees.
Step 2. Create an automatic fixture

@pytest.fixture(autouse=True)
def reset_employees():
    employees.clear()
    yield
    employees.clear()

Make sure import pytest is present.
Step 3. Understand what happens
Before each test
Setup
employees.clear()

Test executes

The test can create, update or delete employees.

After each test
Teardown
employees.clear()

Now each test starts with an empty employee list.
Step 4. Run all tests
uv run pytest -v .\04_python_engineering\test_23_fastapi_employee_api.py


One important detail: your current tests may depend on employee ID 1 being created by an earlier test. Once we introduce test isolation, that assumption will no longer be valid.

We'll fix that next by making each test create its own required data.

Knowledge check: With autouse=True and the default function scope, how many times will this fixture execute if you run 8 test functions?

A. Once

B. Twice

C. Eight times

D. Only when a test modifies the employee list
"""

"""
8 times.
1. Why did two tests fail?
You added this automatic fixture:
@pytest.fixture(autouse=True)def reset_employees():    employees.clear()    yield    employees.clear()



Now every test starts with an empty employee list.

Previously, your PUT and PATCH tests relied on employee ID 1 being created by an earlier POST test.

With test isolation:
1. POST test creates Rahul.
2. POST test finishes; teardown clears the list.
3. PUT test starts with an empty list.
4. Employee ID 1 doesn't exist, so the API returns 404.
5. PATCH test encounters the same situation.
This is actually a useful discovery: tests should not depend on the execution order of other tests.
2. Create a new practice file
Create:

04_python_engineering/test_26_fastapi_isolation.py
"""
