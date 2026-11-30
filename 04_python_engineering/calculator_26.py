"""
Unit Testing with pytest
We'll learn this through a small runnable project, one concept at a time.
1. What is unit testing?
Unit testing means testing individual pieces of code (usually functions) to verify that they produce the expected results.

For example, suppose you have this function:

def add(a, b):
    return a + b

You want to verify that:
- add(10, 20) returns 30.
- add(5, 5) returns 10.
- add(-2, 2) returns 0.
Instead of manually checking these every time, we write automated tests.
2. Install pytest
From your project root, run:

uv add pytest 
if give error, run 
uv add --native-tls pytest

If that works, make it permanent by setting the environment variable in your terminal:
bash
set UV_NATIVE_TLS=true

"""

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    return a / b

"""
4. Create the test file
Create:

04_python_engineering/test_26_calculator.py

Add:
"""