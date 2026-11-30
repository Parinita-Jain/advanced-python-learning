"""
Stage 6 — Project 29: Python Packaging and Modules
Let's understand how Python projects are organised into multiple files and how those files communicate with each other.

This is important when building larger applications such as RAG pipelines, FastAPI applications and LangGraph projects.
Project 29.1 — Understanding Modules
A module is simply a Python file (.py) that contains code such as functions, classes and variables.

We'll create two files.

File 1: 04_python_engineering/29_calculator.py
"""
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

"""
File 2: 04_python_engineering/29_main.py
"""