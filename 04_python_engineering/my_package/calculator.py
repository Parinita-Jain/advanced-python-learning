"""
def add(a, b):
    return a + b

"""

print("Calculator module loaded")

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b


if __name__ == "__main__":
    print("Calculator executed directly")
    print(add(10, 5))

r"""
Now run main_29.py:
python .\04_python_engineering\main_29.py


Expected output:
Calculator module loaded
30
Hello, Python!


Notice that "Calculator executed directly" does not appear.

Why? Because when Python imports calculator.py, its __name__ is "my_package.calculator", not "__main__".

Now execute the calculator file directly:
python .\04_python_engineering\my_package\calculator.py


Expected output:
Calculator module loaded
Calculator executed directly
15
"""

"""
When imported, Python assigns the module its fully qualified name:
__name__ = "my_package.calculator"



When executed directly:
__name__ = "__main__"



That's why we use:
if __name__ == "__main__":    # Execute only when this file runs directly

It prevents code intended for standalone execution from running automatically 
when another module imports the file.

"""
"""
Project 29.5 — Why this matters in real projects
Consider a RAG application:
rag_project/
│
├── main.py
├── ingestion.py
├── retrieval.py
├── generation.py
└── utils.py


Each file contains separate functionality. main.py imports functions from the other modules.

If every module executes its testing or demonstration code during import, 
the application can behave unpredictably.

Using if __name__ == "__main__": prevents that.
Knowledge check
Suppose calculator.py contains:

def add(a, b):
    return a + b

print("Module loaded")

if __name__ == "__main__":
    print(add(10, 20))
"""

"""
Project 29 — Completed
You've covered:
1. Python modules and imports
2. Dynamic imports using importlib
3. Packages and __init__.py
4. Absolute and relative imports
5. if __name__ == "__main__"
6. Organising application code into separate files
One final practical point
Your existing project already uses this structure:
- 01_advanced_python
- 02_async_python
- 03_concurrency
- 04_python_engineering
These are separate folders containing related Python modules. You're already applying the principles of modular project organisation.
Next: Project 30 — Profiling and Optimization
We'll learn:
- time.perf_counter()
- Measuring execution time
- cProfile
- Identifying bottlenecks
- Choosing between list comprehensions, generators and other approaches
This will be useful when optimising document retrieval, embedding generation and RAG pipelines.
"""

"""
Project 30: Profiling and Optimization
Let's learn how to measure Python execution time and identify inefficient code. This is particularly useful when optimising RAG retrieval, document processing and embedding pipelines.
Project 30.1 — Measuring execution time
Objective: Compare two approaches to generating a list of squares.

Create:

04_python_engineering/30_profiling.py
"""