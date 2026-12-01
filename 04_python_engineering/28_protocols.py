
from typing import Protocol


class LLMProvider(Protocol):

    def generate(self, prompt: str) -> str:
        ...


class OpenAIProvider:

    def generate(self, prompt: str) -> str:
        return f"OpenAI response: {prompt}"


class GeminiProvider:

    def generate(self, prompt: str) -> str:
        return f"Gemini response: {prompt}"


def get_answer(provider: LLMProvider, question: str) -> str:
    return provider.generate(question)


openai = OpenAIProvider()
gemini = GeminiProvider()

print(get_answer(openai, "What is RAG?"))
print(get_answer(gemini, "What is RAG?"))

r"""
Step 2. Run:
python .\04_python_engineering\28_protocols.py


Expected output:
OpenAI response: What is RAG?
Gemini response: What is RAG?


Understand the key difference
Notice that neither OpenAIProvider nor GeminiProvider inherits from LLMProvider.

Yet both work because they implement the required generate() method.

This is called structural subtyping or duck typing with a Protocol.

Unlike an abstract base class, a Protocol doesn't require explicit inheritance. 
Type checkers can verify whether an object satisfies its interface.

Suppose we create another class:

class GroqProvider:

    def generate(self, prompt: str) -> str:
        return f"Groq response: {prompt}"

Can we pass a GroqProvider object to get_answer() without inheriting from LLMProvider?

A. Yes

B. No

A. Yes.

GroqProvider doesn't need to inherit from LLMProvider. It only needs to implement the required generate() method.

This is the key difference between an Abstract Base Class and a Protocol:
Abstract Base Class (ABC)	Protocol
Usually requires explicit inheritance	No explicit inheritance required
Enforces abstract methods at runtime	Primarily supports static type checking
Uses ABC and @abstractmethod	Uses Protocol

One important detail: Python does not automatically enforce Protocol compatibility at runtime. 
A static type checker such as Pyright or mypy can identify incompatible implementations.
"""

"""
Project 28 — Completed!
All core topics covered
You've learned:
1. Inheritance
2. Method overriding
3. Polymorphism
4. super()
5. Abstract classes
6. Composition
7. Protocols
These concepts are particularly useful when designing modular AI applications.
Remaining Python Engineering projects
Project	Topic
29	Python Packaging — modules, packages, imports
30	Profiling and Optimization
31	Design Patterns — Factory, Singleton, Strategy, Observer


How They Work Together in Real Code

1. Composition gives you the plug-and-play socket (self.llm = llm_client).
2. Protocol defines the shape of the plug (class LLMClient(Protocol): ...) so your editor 
warns you if you try to plug in an incompatible object.

Next: Project 29 — Python Packaging and Modules.

We'll keep it practical and relatively short so we can move on to LLM, RAG and Agentic AI.
"""

