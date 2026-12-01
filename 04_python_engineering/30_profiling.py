
import time


# Approach 1: Using a normal for loop
start = time.perf_counter()

squares = []

for i in range(1_000_000):
    squares.append(i ** 2)

end = time.perf_counter()

print("For loop time:", end - start)


# Approach 2: Using list comprehension
start = time.perf_counter()

squares = [i ** 2 for i in range(1_000_000)]

end = time.perf_counter()

print("List comprehension time:", end - start)

"""
Step 3. Understand the concepts
- time.perf_counter() provides a high-resolution clock suitable for measuring elapsed time.
- start records the beginning.
- end records the completion.
- end - start calculates execution duration in seconds.
Important: We are measuring execution time, not CPU usage.
Step 4. Experiment
Change 1_000_000 to 10_000_000 in both approaches.

Observe:
- How much execution time increases.
- Whether list comprehension remains faster.
- Whether the difference is significant.
"""
"""
time.perf_counter() is designed for measuring elapsed time with high precision.

A useful distinction:
- time.time() — returns the current system time (Unix timestamp).
- time.perf_counter() — measures elapsed time with high resolution.
Project 30.2 — Profiling with cProfile
So far, we've measured the total execution time. But what if a program has 20 functions and we want to identify which function consumes the most time?

That's where cProfile helps.
Step 1. Create a new file
04_python_engineering/30_cprofile.py
"""
