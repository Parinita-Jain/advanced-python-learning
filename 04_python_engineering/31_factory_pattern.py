"""
Project 31: Design Patterns
Let's start with the Factory Pattern.
Project 31.1 — Factory Pattern
Objective: Create different LLM provider objects without writing object-creation 
logic throughout your application.

Imagine your RAG application supports OpenAI, Gemini and Groq. 
Depending on the user's selection, you want to create the appropriate provider.
Step 1. Create a file
04_python_engineering/31_factory_pattern.py
"""

"""
No—a Protocol alone cannot create objects for you; you need the Factory Pattern to handle object creation,
 while Protocol works alongside it to guarantee all created providers look the same.
Think of the difference between a job description (Protocol) and a recruiter (Factory Pattern):
• Protocol (The Job Description): Defines the rules for what an LLM provider must be able to do 
once it exists (e.g., "Must have a .generate(prompt) method"). 
It contains zero logic and cannot build anything.
• Factory Pattern (The Recruiter): Takes the user's choice 
("openai", "gemini", or "groq"), decides which class to instantiate, 
passes in the right API keys, and hands you back the ready-to-use object.

"""


class OpenAIProvider:

    def generate(self, prompt):
        return f"OpenAI generated: {prompt}"


class GeminiProvider:

    def generate(self, prompt):
        return f"Gemini generated: {prompt}"


class GroqProvider:

    def generate(self, prompt):
        return f"Groq generated: {prompt}"


# Factory function
def get_llm_provider(provider_name):

    if provider_name == "openai":
        return OpenAIProvider()

    elif provider_name == "gemini":
        return GeminiProvider()

    elif provider_name == "groq":
        return GroqProvider()

    else:
        raise ValueError("Unsupported LLM provider")


# Application code
provider = get_llm_provider("gemini")

answer = provider.generate("What is RAG?")

print(answer)

r"""
Step 3. Run it
python .\04_python_engineering\31_factory_pattern.py


Expected output:
Gemini generated: What is RAG?


Step 4. Understand the Factory Pattern
Without a factory, your application might contain object creation logic in multiple places:

if provider_name == "openai":
    provider = OpenAIProvider()
elif provider_name == "gemini":
    provider = GeminiProvider()

With a factory, you centralise that logic:
provider = get_llm_provider("gemini")



The factory decides which object to create and returns it.

Why this matters in GenAI:

Your RAG application can switch between OpenAI, 
Gemini and Groq without changing the code that calls provider.generate().
"""
"""
using both together: the Factory creates the right object, and 
the Protocol acts as the return type so your RAG app doesn't care which provider it received.
"""

from typing import Protocol


# 1. PROTOCOL: Guarantees every provider has the exact same method
class LLMProvider(Protocol):

    def generate(self, prompt: str) -> str:
        ...


# 2. CONCRETE PROVIDERS: Each implements the Protocol differently
class OpenAIProvider:

    def generate(self, prompt: str) -> str:
        return f"[OpenAI] Answer to: {prompt}"


class GeminiProvider:

    def generate(self, prompt: str) -> str:
        return f"[Gemini] Answer to: {prompt}"


class GroqProvider:

    def generate(self, prompt: str) -> str:
        return f"[Groq] Answer to: {prompt}"


# 3. FACTORY: Centralizes object-creation logic in one place
def get_llm_provider(provider_name: str) -> LLMProvider:
    providers = {
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
        "groq": GroqProvider,
    }
    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unsupported provider: {provider_name}")
    return provider_class()


# 4. YOUR RAG APP: Zero creation logic, works with any provider!
def run_rag(user_choice: str, question: str):
    llm: LLMProvider = get_llm_provider(user_choice)
    print(llm.generate(question))


run_rag("gemini", "What is RAG?")

"""
What is the primary advantage of the Factory Pattern?

B. It centralises object creation logic.

The Factory Pattern separates the decision of which object to create from the application code 
that uses that object.

This is useful when supporting multiple LLM providers.
Project 31.2 — Singleton Pattern
Objective: Ensure that a class has only one shared instance.

Imagine your AI application has a configuration manager. 
You want all modules to use the same configuration object rather than creating separate instances.

Create 04_python_engineering/31_singleton_pattern.py.
"""