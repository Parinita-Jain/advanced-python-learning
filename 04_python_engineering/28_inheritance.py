"""
Stage 6 — Project 28: Advanced OOP
We'll now cover four concepts that are particularly useful when working with LangChain, LangGraph and larger Python applications.
1. Inheritance
2. Abstract classes
3. Composition
4. Protocols
We'll take them one at a time.
Project 28.1 — Inheritance
Objective: Create different types of employees that share common functionality but have their own behaviour.

Create:

04_python_engineering/28_inheritance.py
Step 1. Write the code
"""


class Employee:

    def __init__(self, name: str, salary: float):
        self.name = name
        self.salary = salary

    def display_details(self):
        print(f"Name: {self.name}")
        print(f"Salary: {self.salary}")

    def work(self):
        print(f"{self.name} is working")


class Developer(Employee):

    def __init__(self, name: str, salary: float, programming_language: str):
        super().__init__(name, salary)
        self.programming_language = programming_language

    def write_code(self):
        print(f"{self.name} writes code using {self.programming_language}")

    def work(self):
        super().work()
        print(f"{self.name} is developing software")


class Trainer(Employee):

    def __init__(self, name: str, salary: float, subject: str):
        super().__init__(name, salary)
        self.subject = subject

    def conduct_training(self):
        print(f"{self.name} teaches {self.subject}")

    def work(self):
        print(f"{self.name} is conducting training")


developer = Developer("Rahul", 80000, "Python")
trainer = Trainer("Priya", 60000, "Data Science")

developer.display_details()
developer.write_code()

print()

trainer.display_details()
trainer.conduct_training()

print()

print(isinstance(developer, Employee))
print(isinstance(trainer, Employee))

employees = [
    Developer("Rahul", 80000, "Python"),
    Trainer("Priya", 60000, "Data Science")
]

for employee in employees:
    employee.work()
r"""
python .\04_python_engineering\28_inheritance.py

Step 3. Understand the concepts
- Employee is the parent/base class.
- Developer and Trainer are child/derived classes.
- Both child classes inherit name, salary and display_details().
- super().__init__() calls the parent class constructor.
- Each child class adds its own attributes and methods.
The advantage is that we don't need to rewrite common employee functionality in every class.
Step 4. Experiment
Inside the code, add:

print(isinstance(developer, Employee))
print(isinstance(trainer, Employee))

Both returned True
"""

"""
This is the key benefit of inheritance: code reuse without duplicating common functionality.
Project 28.2 — Method Overriding
Now let's introduce another important OOP concept.

Suppose both developers and trainers need a method called work(), but their actual work is different.

Add this method to the Employee class:

def work(self):
    print(f"{self.name} is working")

Then add a method with the same name to Developer:

def work(self):
    print(f"{self.name} is developing software")

And to Trainer:

def work(self):
    print(f"{self.name} is conducting training")

Now execute:
developer.work()
trainer.work()

Expected output:
Rahul is developing software
Priya is conducting training


Concept: Method overriding occurs when a child class provides its own implementation of a 
method inherited from its parent.
"""

"""
Python follows the inheritance hierarchy when looking for a method.

If Developer doesn't define work(), Python looks in its parent class, Employee, and executes that implementation.

This is called method resolution.
Project 28.3 — Polymorphism
Polymorphism means the same method name can produce different behaviour depending on the object.

Try this:

employees = [
    Developer("Rahul", 80000, "Python"),
    Trainer("Priya", 60000, "Data Science")
]

for employee in employees:
    employee.work()

Expected output:
Rahul is developing software
Priya is conducting training


Notice:
- Same method call: employee.work()
- Different objects: Developer, Trainer
- Different behaviour: determined by the object's class.
Knowledge check
Which OOP concept does this example demonstrate?

A. Encapsulation
B. Inheritance
C. Polymorphism
D. Abstraction
"""
"""
You've now covered three important OOP concepts:
Concept	Meaning
Inheritance	Child class reuses parent functionality
Method overriding	Child provides its own implementation
Polymorphism	Same method call produces different behaviour depending on the object

Project 28.4 — super() in method overriding
One more practical experiment.

Suppose you want the Developer to perform its own work and execute the parent's work() method.

Modify Developer.work():

def work(self):
    super().work()
    print(f"{self.name} is developing software")

developer.work()



Expected output:
Rahul is working
Rahul is developing software


Here, super().work() calls the parent's implementation.
"""

"""
You've completed the inheritance fundamentals:
- Parent and child classes
- super()
- Method overriding
- Polymorphism
- Method resolution
Project 28.5 — Abstraction
Abstraction means exposing essential functionality while hiding implementation details.

For example, in an AI application, you might have different LLM providers: OpenAI, Gemini and Groq. Each provider has its own implementation, but your application expects a common method called generate().

Let's build that.

Create 04_python_engineering/28_abstraction.py.

Step 1. Write this code:
"""
