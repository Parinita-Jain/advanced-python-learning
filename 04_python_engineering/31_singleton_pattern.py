"""
class AppConfig:

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance


# Create two objects
config1 = AppConfig()
config2 = AppConfig()

# Assign values
config1.model = "gpt-4o-mini"
config1.temperature = 0.7

print(config2.model)
print(config2.temperature)

print(config1 is config2)
"""
r"""
Step 2. Run it
python .\04_python_engineering\31_singleton_pattern.py


Expected output:
gpt-4o-mini
0.7
True


Step 3. Understand the concept
- __new__() controls object creation.
- _instance stores the single instance.
- If no instance exists, Python creates one.
- Otherwise, it returns the existing instance.
Therefore, config1 and config2 refer to the same object.

Practical AI example: A shared configuration object can provide model names, 
API settings and application configuration across different modules.
"""
"""
Imagine a single shared whiteboard hanging in an office—no matter how many employees ask for "the whiteboard," everyone is looking at and writing on the exact same board.
This code demonstrates the Singleton Pattern, which is a rule that forces a Python class to create only one single object in memory, no matter how many times you try to create a new one.

How the Code Works (Step-by-Step)

1. _instance = None (The Storage Slot):
Think of this as an empty parking spot reserved for our single object.
 Before the program starts, the spot is empty (None).
2. def __new__(cls): (The Security Guard at the Door):
Normally, when you write AppConfig(), Python builds a brand-new object from scratch. 
__new__ is the gatekeeper that runs before an object is built:
	• if cls._instance is None: The guard checks the parking spot. 
    If it's empty, Python builds one real AppConfig object
      (super().__new__(cls)) and parks it in _instance.
	• return cls._instance: If the parking spot already has an object in it, 
    the guard refuses to build a new one and simply hands you the exact same object 
    that is already parked there.
3. config1 and config2 are Two Names for the Same Thing:
	• When you run config1 = AppConfig(), 
    Python creates the object.
	• When you run config2 = AppConfig(), 
    Python hands you back config1 again.
	• When you write config1.model = "gpt-4o-mini", 
    config2.model instantly sees "gpt-4o-mini" too—
    because config1 and config2 are literally pointing to the exact same object 
    in RAM (config1 is config2 prints True).

Why This Is Useful in AI Apps

In a large AI project with 10 different files (one for database, one for RAG retrieval, 
one for the chat UI), you don't want each file creating its own separate settings or 
opening separate heavy database connections. A Singleton ensures every file 
shares the exact same configuration (like model = "gpt-4o-mini" and temperature = 0.7) 
without accidentally creating duplicates.
(Note: In modern Python, developers often achieve the exact same result much more simply by 
creating one object inside a file like config.py and importing that object everywhere, 
rather than writing __new__ manually.)
"""

"""
your observation about modern Python is absolutely valid. In fact, I would recommend learning both approaches but using the simpler one in most application projects.
1. Traditional Singleton using __new__()
What we just implemented:

config1 = AppConfig()
config2 = AppConfig()

print(config1 is config2)  # True

It explicitly controls object creation.
2. Simpler approach — Shared module instance
Create this structure:

04_python_engineering/
│
├── app_config.py
├── module_a.py
├── module_b.py
└── 31_singleton_module.py

in app_config.py write code. check file.
check rest files for code.
"""

import module_a
import module_b

from app_config import config

print("Same object:", config is module_a.config)
print("Same object:", config is module_b.config)

r"""
Run:
python .\04_python_engineering\31_singleton_module.py
"""

"""
3. Why does this work?
Python caches imported modules in sys.modules.

When another module imports app_config, Python normally reuses the already-loaded module rather than executing it again. Consequently, everyone importing config gets a reference to the same object.

Important distinction: This provides a shared instance within the same Python process. It does not guarantee one instance across multiple processes or separate application workers.

For our learning, remember:
- __new__() Singleton: explicitly controls instance creation.
- Module-level shared object: simpler and often sufficient for application configuration.
I would use the second approach in most of our RAG and Agentic AI projects.
"""

"""
Project 31.3 — Strategy Pattern
Now let's learn a pattern that is particularly useful in AI applications.

Objective: Switch between different algorithms or implementations without changing the main application logic.

Imagine your RAG application supports three retrieval strategies:
- Similarity search
- Keyword search
- Hybrid search
Create 04_python_engineering/31_strategy_pattern.py.
Step 1. Write the code
"""