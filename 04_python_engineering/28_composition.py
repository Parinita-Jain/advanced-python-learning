"""
Project 28.6 — Composition
Objective: Understand how one class can contain an object of another class.

Remember:
- Inheritance: Developer is an Employee.
- Composition: Employee has a Department.
Step 1. Create the file
04_python_engineering/28_composition.py
Step 2. Write the code
"""


class Department:

    def __init__(self, name: str, manager: str):
        self.name = name
        self.manager = manager

    def display_department(self):
        print(f"Department: {self.name}")
        print(f"Manager: {self.manager}")


class Employee:

    def __init__(self, name: str, salary: float, department: Department):
        self.name = name
        self.salary = salary
        self.department = department

    def display_details(self):
        print(f"Employee: {self.name}")
        print(f"Salary: {self.salary}")
        self.department.display_department()


# Create a Department object
it_department = Department("IT", "Rahul")

# Pass the Department object into Employee
employee = Employee("Priya", 60000, it_department)

employee.display_details()

employee2 = Employee("Rahul", 80000, it_department)

print(employee.department is employee2.department)
r"""
Step 3. Run it
python .\04_python_engineering\28_composition.py

Expected output:
Employee: Priya
Salary: 60000
Department: IT
Manager: Rahul


Step 4. Understand what happened
1. We created a Department object.
2. We passed that object into the Employee constructor.
3. The Employee object now holds a reference to the Department object.
4. The Employee can access Department functionality through self.department.
This is composition.

Why is this useful in AI applications?

Imagine an AI application:
- RAGPipeline has a Retriever.
- RAGPipeline has an LLM.
- RAGPipeline has a DocumentProcessor.
Each component has its own responsibility, and the main pipeline combines them.

One more experiment: Shared objects
Add these lines:
employee2 = Employee("Rahul", 80000, it_department)
print(employee.department is employee2.department)

Both employees refer to the same Department object, not separate copies.

If you change:
it_department.manager = "Amit"



Both employees will see the updated manager.
"""

"""
Both employees reference the same Department object (it_department). Therefore, changing the manager through employee2 also changes what employee sees.

This is called shared object reference.
Inheritance vs Composition
Inheritance	Composition
Developer is an Employee	Employee has a Department
Uses parent-child relationship	Uses object references
class Developer(Employee)	self.department = department
Promotes code reuse	Promotes modularity and flexibility

Project 28.7 — Protocols
One final important OOP concept: Protocol.

Protocols allow us to define what methods an object should provide, without requiring it to inherit from a particular parent class.

This is particularly useful when integrating different LLM providers and tools.

Create 04_python_engineering/28_protocols.py.

Step 1. Write this code:
"""