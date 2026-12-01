from my_package.calculator import add
from my_package.greetings import greet

print(add(10, 20))
print(greet("Python"))

r"""
Run from your project root:
python .\04_python_engineering\main_29.py
"""

"""

The dot (.) represents the current package.

For example:
from .calculator import add



means import add from calculator.py within the current package.
Project 29.3 — Absolute vs Relative Imports
Two common ways to import modules:

1. Absolute import
from my_package.calculator import add



Specifies the package path from the project's import root.

2. Relative import
from .calculator import add



Specifies the module relative to the current package.
Absolute import	Relative import
Explicit package path	Uses dots
Easier to understand across packages	Convenient within a package
from my_package.calculator import add	from .calculator import add

"""

"""
from .calculator import add

Because both calculator.py and greetings.py are inside the same package, the single dot refers to their common package.

Quick reference:
Syntax	Meaning
.	Current package
..	Parent package
...	One level above the parent package

Project 29.4 — Understanding if __name__ == "__main__"
This is particularly important when importing modules.

Create or modify my_package/calculator.py:
print("Calculator module loaded")

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b


if __name__ == "__main__":
    print("Calculator executed directly")
    print(add(10, 5))
"""