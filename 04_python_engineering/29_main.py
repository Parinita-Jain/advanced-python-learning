#from calculator import add, subtract
"""
import importlib

# Load the module dynamically using its string filename (without .py)
calculator = importlib.import_module("29_calculator")

# Extract the functions so you can call them directly
add = calculator.add
subtract = calculator.subtract

print(add(10, 5))
print(subtract(10, 5))

print(add(10, 5))
print(subtract(10, 5))

"""
#----------------------
"""
Yes—you can use Python's built-in __import__() function as a shorter one-liner, or load the file directly by its path using importlib.util.
Here are the other two ways to do it without renaming 29_calculator.py:

1. The Shortest One-Liner (__import__)

Python has a built-in __import__() function that works just like importlib.import_module(), 
without needing to import importlib first:

"""
"""
calc = __import__("29_calculator")
add, subtract = calc.add, calc.subtract

print(add(10, 5))
print(subtract(10, 5))

"""
"""
• Best for: Quick practice scripts where you want the 
fewest lines of code.

2. Load by Exact File Path (importlib.util)

If 29_calculator.py is in a different folder or you want full control over loading the file directly 
from disk:
"""

"""
import importlib.util

spec = importlib.util.spec_from_file_location("calculator", "29_calculator.py")
calc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calc)

add, subtract = calc.add, calc.subtract

print(add(10, 5))
print(subtract(10, 5))

"""

"""
• Best for: Loading files from any directory path (e.g., "folder/29_calculator.py").

Which One Should You Pick?

Use __import__("29_calculator") if this is a personal practice or class exercise and both files are 
in the same folder—it is the simplest and cleanest way. (In real-world projects, developers 
avoid starting filenames with numbers specifically so standard from calculator import add works.)
"""

import importlib

# Load the module dynamically using its string filename (without .py)
calculator = importlib.import_module("29_calculator")

# Extract the functions so you can call them directly
add = calculator.add
subtract = calculator.subtract

print(add(10, 5))
print(subtract(10, 5))

print(add(10, 5))
print(subtract(10, 5))

r"""
Run it
From your project root:
python .\04_python_engineering\29_main.py
"""
"""
Understand the three important steps
1. spec_from_file_location() — creates a module specification from the file path.
2. module_from_spec() — creates a module object.
3. exec_module() — executes the Python file and loads its definitions into that module.
One advantage of Path(__file__).with_name() is that it locates the other file relative to 
the current script, rather than depending on the terminal's working directory.
One important distinction
In real-world Python projects, we generally prefer normal imports with meaningful filenames 
and proper packages. Dynamic loading is useful when you specifically need to load a module by path 
or its filename doesn't support ordinary import syntax.

Method	Recommendation	Reason
importlib.import_module()	Good	Dynamically imports a module by its import name
__import__()	Not recommended	Older, less readable approach
importlib.util.spec_from_file_location()	Best for this exercise	Loads a Python file using its exact path

"""

"""
Project 29.1 completed
Let's move to Project 29.2 — Packages and __init__.py.

A package is a directory containing Python modules. 
Traditionally, an __init__.py file marks that directory as a regular Python package.

We'll create a small package and import its functions using normal Python imports. 
This is how we'll organise larger RAG and Agentic AI projects.

Create this structure:

04_python_engineering/
│
├── my_package/
│   ├── __init__.py
│   ├── calculator.py
│   └── greetings.py
│
└── main_29.py
"""