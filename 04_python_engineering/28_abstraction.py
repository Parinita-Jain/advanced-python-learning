
from abc import ABC, abstractmethod


class LLMProvider(ABC):

    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass


class OpenAIProvider(LLMProvider):

    def generate(self, prompt: str) -> str:
        return f"OpenAI generated an answer for: {prompt}"


class GeminiProvider(LLMProvider):

    def generate(self, prompt: str) -> str:
        return f"Gemini generated an answer for: {prompt}"


openai = OpenAIProvider()
gemini = GeminiProvider()

print(openai.generate("What is RAG?"))
print(gemini.generate("What is RAG?"))

"""
Step 2. Run:
python .\04_python_engineering\28_abstraction.py


Expected output:
OpenAI generated an answer for: What is RAG?
Gemini generated an answer for: What is RAG?


Understand these three things:
1. ABC makes LLMProvider an abstract base class.
2. @abstractmethod declares a method that concrete subclasses must implement.
3. OpenAIProvider and GeminiProvider provide their own implementations.
You cannot directly instantiate LLMProvider because it has an unimplemented abstract method.
"""
"""
One important experiment
What happens if we create a child class but forget to implement generate()?

class GroqProvider(LLMProvider):
    pass

groq = GroqProvider()

Python raises a TypeError because GroqProvider has not implemented the inherited abstract method generate().

Even though GroqProvider inherits from LLMProvider, it must provide its own implementation before it can be instantiated.
What we've learned about abstraction
- ABC defines an abstract base class.
- @abstractmethod defines a required method.
- Child classes must implement all inherited abstract methods.
- Abstract classes cannot be instantiated directly.
Why this matters for GenAI: You can define a common interface for different LLM providers. 
Your RAG application can work with OpenAI, Gemini or Groq without changing the overall 
application structure.


Project 28.6 — Composition
Composition is another important OOP concept, particularly useful when designing modular AI applications.

We'll build an example where an Employee has a Department object rather than inheriting from it.

But first, one distinction:
- Inheritance: Developer is an Employee.
- Composition: Employee has a Department.
We'll implement this in the next lesson.
"""

