"""
import pytest
from calculator_26 import add, subtract, multiply, divide


def test_add():
    assert add(10, 20) == 30


def test_subtract():
    assert subtract(10, 5) == 5


def test_multiply():
    assert multiply(4, 5) == 20


def test_divide():
    assert divide(10, 2) == 5
"""
"""
1. Test filename
The filename should follow either pattern:
- test_*.py — e.g. test_26_calculator.py
- *_test.py — e.g. calculator_test.py
2. Test function name
Every test function should start with test_.

Quick revision
Element	Naming convention
Test file	Starts with test_ or ends with _test.py
Test function	Starts with test_
Test class	Starts with Test (without an __init__ method)

Your current naming is correct:
- test_26_calculator.py Correct
- test_add() Correct
- calculator_26.py — regular module name, also valid.

the test filename must follow pytest's naming convention for automatic discovery.

For example:
Filename	Automatically discovered?
test_calculator.py	Yes
calculator_test.py	Yes
calculator.py	No
26_calculator.py	No

There is one qualification: you can customise pytest's discovery rules in pyproject.toml, 
so test_ is not absolutely mandatory.

For now, follow the standard convention: test_*.py for files and test_*() for functions.

Next concept: Testing failures
Let's deliberately introduce an incorrect expected result:
"""
r"""
def test_add():
    assert add(10, 20) == 40

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>uv run pytest -v
warning: The `UV_NATIVE_TLS` environment variable is deprecated and will be removed in a future release. Use `UV_SYSTEM_CERTS` instead.
=========================================================================== test session starts ===========================================================================
platform win32 -- Python 3.11.9, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\hp\Documents\Austria\Advanced_python_learning\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\hp\Documents\Austria\Advanced_python_learning
configfile: pyproject.toml
plugins: anyio-4.16.0
collected 4 items                                                                                                                                                          

04_python_engineering/test_26_calculator.py::test_add FAILED                                                                                                         [ 25%]
04_python_engineering/test_26_calculator.py::test_subtract PASSED                                                                                                    [ 50%]
04_python_engineering/test_26_calculator.py::test_multiply PASSED                                                                                                    [ 75%]
04_python_engineering/test_26_calculator.py::test_divide PASSED                                                                                                      [100%]

================================================================================ FAILURES =================================================================================
________________________________________________________________________________ test_add _________________________________________________________________________________

    def test_add():
>       assert add(10, 20) == 40
E       assert 30 == 40
E        +  where 30 = add(10, 20)

04_python_engineering\test_26_calculator.py:57: AssertionError
========================================================================= short test summary info =========================================================================
FAILED 04_python_engineering/test_26_calculator.py::test_add - assert 30 == 40
======================================================================= 1 failed, 3 passed in 0.25s =======================================================================

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

You'll see a failure showing the expected value (40) and actual value (30).
"""

"""
Excellent! This is exactly how pytest should behave when a test fails.

Let's interpret your output.
1. Test summary
3 passed
 1 failed

Test	Expected	Actual	Result
test_add()	40	30	Failed
test_subtract()	5	5	Passed
test_multiply()	20	20	Passed
test_divide()	5	5	Passed

2. Understanding the failure
This is the most important line:

E       assert 30 == 40
E        +  where 30 = add(10, 20)

It tells you:
1. add(10, 20) executed successfully.
2. The function returned 30.
3. Your test expected 40.
4. Therefore, the assertion failed.
Important: The failure is in the test's expected value, not necessarily in the actual function.
3. What about the UV warning?
UV_NATIVE_TLS environment variable is deprecated


This is a warning about an environment variable, not a pytest failure. Your tests ran normally.

You can address it later; it doesn't affect this lesson.

Next concept: Testing edge cases
A good test suite shouldn't only test normal inputs. It should also test unusual or boundary inputs.

For example:

"""
"""
def test_add_negative_numbers():
    assert add(-10, -20) == -30


def test_add_zero():
    assert add(10, 0) == 10

"""

"""
Does pytest provide a feature called pytest.raises() to test whether a particular exception is raised?

Exactly! pytest.raises() allows us to verify that a particular exception is raised.
1. Update your test file
Add this import at the top:
import pytest
"""
"""
def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)
"""
"""
04_python_engineering/test_26_calculator.py::test_add PASSED                                                                                                         [ 20%]
04_python_engineering/test_26_calculator.py::test_subtract PASSED                                                                                                    [ 40%]
04_python_engineering/test_26_calculator.py::test_multiply PASSED                                                                                                    [ 60%]
04_python_engineering/test_26_calculator.py::test_divide PASSED                                                                                                      [ 80%]
04_python_engineering/test_26_calculator.py::test_divide_by_zero PASSED    

Why? Because the test expects ZeroDivisionError, and your function raises exactly that exception.
3. Important distinction
Consider these two tests:

Test A
def test_divide_by_zero():    divide(10, 0)



This fails because the exception is unexpected.

Test B
def test_divide_by_zero():    with pytest.raises(ZeroDivisionError):        divide(10, 0)



This passes because the exception is expected.
Knowledge check
What happens if you write:
with pytest.raises(ValueError):    divide(10, 0)



A. Test passes.

B. Test fails because the actual exception is ZeroDivisionError, not ValueError.

C. Python automatically converts ZeroDivisionError into ValueError.
"""

"""
Next concept: Testing multiple inputs with parametrization
Suppose you want to test addition with five different input combinations.

You could write five separate test functions. But pytest provides a cleaner approach: @pytest.mark.parametrize.

Add this to test_26_calculator.py:
"""
"""
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (10, 20, 30),
        (5, 5, 10),
        (-10, -20, -30),
        (10, 0, 10),
        (100, 200, 300)
    ]
)
def test_add_multiple(a, b, expected):
    assert add(a, b) == expected
"""
"""
collected 10 items                                                                                                                                                         

04_python_engineering/test_26_calculator.py::test_add PASSED                                                                                                         [ 10%]
04_python_engineering/test_26_calculator.py::test_subtract PASSED                                                                                                    [ 20%]
04_python_engineering/test_26_calculator.py::test_multiply PASSED                                                                                                    [ 30%]
04_python_engineering/test_26_calculator.py::test_divide PASSED                                                                                                      [ 40%]
04_python_engineering/test_26_calculator.py::test_divide_by_zero PASSED                                                                                              [ 50%]
04_python_engineering/test_26_calculator.py::test_add_multiple[10-20-30] PASSED                                                                                      [ 60%]
04_python_engineering/test_26_calculator.py::test_add_multiple[5-5-10] PASSED                                                                                        [ 70%]
04_python_engineering/test_26_calculator.py::test_add_multiple[-10--20--30] PASSED                                                                                   [ 80%]
04_python_engineering/test_26_calculator.py::test_add_multiple[10-0-10] PASSED                                                                                       [ 90%]
04_python_engineering/test_26_calculator.py::test_add_multiple[100-200-300] PASSED                                                                                   [100%]

ach tuple in the parameter list becomes a separate test execution.

Now, your second question is important. Let's understand how to test multiple conditions when some are expected to raise exceptions.
1. Multiple inputs, different expected exceptions
Suppose you want to test division:
Input	Expected result
divide(10, 2)	5
divide(10, 0)	ZeroDivisionError
divide(20, 0)	ZeroDivisionError
divide(15, 3)	5

You can use parametrization with pytest.raises():
"""
"""
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (10, 2, 5),
        (10, 0, ZeroDivisionError),
        (20, 0, ZeroDivisionError),
        (15, 3, 5)
    ]
)
def test_divide(a, b, expected):

    if expected == ZeroDivisionError:
        with pytest.raises(expected):
            divide(a, b)
    else:
        assert divide(a, b) == expected
"""
"""
Here:
- Normal inputs are checked using assert.
- Inputs expected to raise an exception are checked using pytest.raises().
Result: Four separate test cases. All four should pass.
2. What if different inputs raise different exceptions?
For example, one input raises ZeroDivisionError, another raises ValueError.

You can specify the expected exception separately for each test case, just as above.
Knowledge check
Suppose you have five parametrized inputs:
- 3 produce correct results.
- 1 raises the expected exception.
- 1 raises an unexpected exception.
How many tests pass?

A. 3

B. 4

C. 5

D. 2
"""

"""
To handle both valid results and expected exceptions cleanly in a single 
@pytest.mark.parametrize decorator, use contextlib.nullcontext() alongside pytest.raises().
Here is a complete, runnable example demonstrating all 5 cases (4 passing tests and 1 failing test 
due to the unexpected exception):

"""
"""
from contextlib import nullcontext
import pytest

# Function under test
def divide(a: int, b: int) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

@pytest.mark.parametrize(
    "a, b, expected, expectation",
    [
        # 1-3: Produce correct results (use nullcontext)
        (10, 2, 5.0, nullcontext()),
        (9, 3, 3.0, nullcontext()),
        (-6, 2, -3.0, nullcontext()),

        # 4: Raises the expected exception (passes)
        (10, 0, None, pytest.raises(ValueError, match="Cannot divide by zero")),

        # 5: Raises an unexpected exception -> TypeError instead of ValueError (fails)
        (10, "2", None, pytest.raises(ValueError)),
    ],
)
def test_divide(a, b, expected, expectation):
    with expectation:
        result = divide(a, b)
        assert result == expected
"""

"""
Next concept: Fixtures
So far, we've tested individual functions. But real applications often need test data or setup before each test.

Pytest provides fixtures for this.

For example, suppose every employee test needs an employee record.

Create this in test_26_calculator.py temporarily to understand the concept:
"""
"""
import pytest

@pytest.fixture(scope="function")
def employee():
    print("Creating employee")
    return {
        "name": "Rahul",
        "age": 30,
        "department": "IT"
    }


def test_employee_name(employee):
    assert employee["name"] == "Rahul"


def test_employee_age(employee):
    assert employee["age"] == 30

"""
"""
Now, regarding why you aren't seeing Creating employee in the terminal, there are two things to check.
1. Pytest captures print statements by default
Pytest captures output from print() and hides it when tests pass.

Run:
uv run pytest -v -s

The -s option disables output capture.

You should see:
Creating employee
Creating employee
"""

"""
Here, employee is a fixture. Pytest automatically provides
 its returned dictionary to each test that requests it as an argument.
"""

"""
Each test gets its own fixture execution and its own dictionary.
What if you want to share the fixture?
You can change its scope:
@pytest.fixture(scope="module")
def employee():    
    return {"name": "Rahul"}



Common fixture scopes:
Scope	Execution
function	Once per test function (default)
class	Once per test class
module	Once per Python test module
session	Once per entire pytest session
"""
"""
Project 26 — Next concept: Fixture setup and teardown
Fixtures can do more than provide test data. They can also perform setup before a test and cleanup after it.

For example, imagine connecting to a database before testing and disconnecting afterwards.
"""

import pytest


@pytest.fixture
def database():
    print("\nConnecting to database")

    db = {"connected": True}

    yield db

    print("Disconnecting from database")
    db["connected"] = False


def test_database_connection(database):
    assert database["connected"] is True

"""

Understand yield
A fixture using yield has three stages:
1. Code before yield → setup.
2. Value after yield → provided to the test.
3. Code after yield → teardown (cleanup).

In a pytest fixture, yield acts as a pause button that separates setup from teardown, while simultaneously handing the db dictionary over to your test function.

Step-by-Step Execution Flow

1. Setup (Before yield):
Before test_database_connection starts, pytest runs the fixture from the top down to yield:
	• Prints "Connecting to database"
	• Creates db = {"connected": True}
2. Hand-off & Pause (At yield db):
	• yield db sends the db dictionary into test_database_connection(database) as the database argument.
	• The database() fixture pauses right at the yield line and waits.
3. Test Execution:
	• test_database_connection runs assert database["connected"] is True (which passes).
4. Teardown / Cleanup (After yield):
	• As soon as the test finishes (whether it passes or fails), pytest resumes the fixture on the line immediately after yield.
	• Prints "Disconnecting from database"
	• Sets db["connected"] = False

Why Use yield Instead of return?

If you used return db, the function would exit immediately and you would have no way to run cleanup code 
(like closing a database connection, deleting temporary files, or resetting state) 
after the test completes. yield guarantees that teardown runs cleanly after the test finishes.

The teardown executes even if the test fails, provided the fixture reached its yield.

"""
"""
Quick revision: Fixture lifecycle
1. Setup

Code before yield — establish resources.


2. Test execution

The test receives the fixture value.


3. Teardown

Code after yield — release resources.
"""
"""
Next concept: Testing FastAPI endpoints
This is particularly relevant to your upcoming RAG and LLM projects.

We'll use FastAPI's TestClient to test endpoints without manually opening Swagger or sending requests through Postman.

We'll test:
1. GET endpoint
2. POST endpoint
3. Response status codes
4. Invalid input and validation errors
5. Missing resources (404)

Next, we'll create a small test file for your existing Employee API.
"""