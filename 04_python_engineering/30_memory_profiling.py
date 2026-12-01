import sys

# Create a list containing one million numbers
numbers = [i for i in range(1_000_000)]

# Create a generator containing one million numbers
numbers_generator = (i for i in range(1_000_000))

# Measure their memory sizes
print("List memory:", sys.getsizeof(numbers), "bytes")
print("Generator memory:", sys.getsizeof(numbers_generator), "bytes")

#Add:
print(next(numbers_generator))
print(next(numbers_generator))
print(next(numbers_generator))

r"""
python .\04_python_engineering\30_memory_profiling.py
List memory: 8448728 bytes
Generator memory: 200 bytes

0
1
2
"""
"""
Exact values can vary by Python version and platform.
Step 4. Understand what happened
List
~8.4 MB
Illustrative memory usage
- Stores all one million elements in memory.
- Values are available immediately.
- Uses more memory.

Generator
~200 bytes
Illustrative generator object size
- Does not store all one million values.
- Produces values one at a time when requested.
- Uses considerably less memory.

Important: sys.getsizeof() measures the object's shallow size, not the complete memory footprint of everything it references. 
A list's contained integer objects are not included in that measurement.
"""
"""
The brackets make all the difference: square brackets [ ... ] tell Python to build a List immediately, while round parentheses ( ... ) tell Python to create a Generator.
Even though the code inside looks identical, those two outer symbols trigger completely different behaviors in Python:

1. Square Brackets [ ... ] → List Comprehension (Eager)

python
numbers = [i for i in range(1_000_000)]
Use code with caution.
• What it does: Python immediately runs the loop from 0 to 999,999, creates every single number, and stores all 1,000,000 items in your computer's RAM at once.
• Why it uses ~8.4 MB (8,448,728 bytes): You are holding a massive box packed with a million items inside it.

2. Round Parentheses ( ... ) → Generator Expression (Lazy)

python
numbers_generator = (i for i in range(1_000_000))
Use code with caution.
• What it does: Python does not run the loop yet. Instead, it creates a tiny "recipe" object that remembers how to calculate the next number only when you ask for it (using next() or a for loop).
• Why it uses only 200 bytes: It isn't holding any of the million numbers in RAM—it only holds the instructions for generating one number at a time, then throws it away before making the next one.

Quick Real-Life Analogy

• List [ ... ]: Buying 1,000,000 bottled waters at the store and stacking them all in your living room (8.4 MB of space).
• Generator ( ... ): Installing a water tap on your wall (200 bytes of space). You have access to 1,000,000 glasses of water, but you only pour one glass when you are actually thirsty.
(Note: Because a generator pours one item at a time, you can only loop through it once—once it reaches the end, it is empty, whereas a list stays in memory and can be reused as many times as you want.)
Would you like to see:
• How to pull values out of numbers_generator using next() or a for loop
• What happens if you try to loop over a generator a second time

"""
"""
No, it is not a tuple—Python does not have "tuple comprehensions."
Even though regular tuples use round parentheses (1, 2, 3), putting a for loop inside round parentheses (i for i in ...) always creates a generator object, never a tuple.

Why Python Designed It This Way

• Tuples are immutable (unchangeable): A tuple has to know its exact size and all its items the instant it is created.
• Generators are lazy: Python's creators decided that (x for x in ...) was far more useful as a memory-saving generator than as a tuple comprehension.

How to See the Difference Yourself

If you check their types in Python:
python
a = (1, 2, 3)                  # Regular values -> <class 'tuple'>
b = (i for i in range(3))      # Loop inside () -> <class 'generator'>
Use code with caution.

How to Actually Create a Tuple from a Loop

If you genuinely need a tuple instead of a generator, you have to wrap the generator inside the tuple() function:
python
numbers_tuple = tuple(i for i in range(1_000_000))
Use code with caution.
(Keep in mind that tuple(...) will immediately generate all 1,000,000 numbers and store them in RAM, taking up ~8 MB just like a list.)

"""

"""
Compare the approaches
Approach	Memory usage
List comprehension	Stores all values
Generator expression	Produces values on demand
list(generator)	Stores all generated values

Practical RAG example
Imagine processing 10,000 PDF documents.

List approach:

documents = [process_pdf(file) for file in files]

for document in documents:
    upload_to_vector_db(document)

All processed documents are retained in memory.

Generator approach:

documents = (process_pdf(file) for file in files)

for document in documents:
    upload_to_vector_db(document)

Each document is processed when requested by the loop, rather than storing all processed documents together.

This can significantly reduce memory usage, although the memory used by each document and the vector database still matters.
Knowledge check
What happens when you execute this?
numbers = (i for i in range(5))
print(next(numbers))
print(next(numbers))
print(next(numbers))



A. 0, 1, 2

B. 1, 2, 3

C. 0, 0, 0

D. Error
"""

"""
The generator remembers where it stopped. It doesn't restart from zero.
Project 30.4 — Measuring actual memory consumption
One important limitation of sys.getsizeof() is that it measures only the shallow size of an object.

For example, it measures the list container but doesn't include all the integer objects stored inside it.

Let's use a more complete memory measurement approach with tracemalloc.

Create 04_python_engineering/30_tracemalloc.py:
"""