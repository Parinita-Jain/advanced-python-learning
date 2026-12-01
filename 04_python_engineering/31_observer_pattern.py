class Logger:

    def update(self, event):
        print(f"Logger: {event}")


class EmailNotifier:

    def update(self, event):
        print(f"Email notification: {event}")


class Dashboard:

    def update(self, event):
        print(f"Dashboard updated: {event}")


class EventManager:

    def __init__(self):
        self.observers = []

    def subscribe(self, observer):
        self.observers.append(observer)

    def notify(self, event):
        for observer in self.observers:
            observer.update(event)


# Create observers
logger = Logger()
email = EmailNotifier()
dashboard = Dashboard()

# Create event manager
event_manager = EventManager()

# Subscribe observers
event_manager.subscribe(logger)
event_manager.subscribe(email)
event_manager.subscribe(dashboard)

# Trigger an event
event_manager.notify("RAG pipeline completed")

r"""
python .\04_python_engineering\31_observer_pattern.py

Step 4. Understand the concept
1. EventManager maintains a list of observers.
2. Each observer subscribes using subscribe().
3. When an event occurs, notify() calls every observer's update() method.
4. We can add or remove observers without changing the EventManager's notification logic.
AI application example: When a document ingestion job completes, 
multiple components could respond: logging, notifications and dashboard updates.

"""

"""
Project 31 — Completed!
All four design patterns covered
Pattern	Purpose	AI application
Factory	Centralises object creation	Selecting LLM providers
Singleton	Shared instance	Application configuration
Strategy	Switch algorithms	RAG retrieval strategies
Observer	Notify multiple subscribers	Workflow events and monitoring

Stage 6 — Python Engineering completed!
You've now completed Projects 20–31, covering:
- Type hints and dataclasses
- Pydantic and FastAPI
- Enums and logging
- Pytest and mocking
- Advanced OOP
- Python packaging
- Profiling and optimisation
- Design patterns
What's next?
We're ready to move into Stage 7 — GenAI and LLM Engineering.

I suggest starting with:
1. Traditional ML vs Generative AI
2. How LLMs work internally
3. Tokens, tokenisation and context windows
4. Transformers and attention mechanism
5. Embeddings
6. Prompt engineering
7. LLM APIs, structured output and function calling
8. Streaming and asynchronous LLM calls
We'll use runnable Python projects, just as we've been doing.

Next up: Stage 7, Project 32 — Understanding LLMs and Tokens.
"""
r"""
Now we're moving from Python engineering into the concepts and practical skills needed to build LLM, RAG and Agentic AI applications.

We'll continue with small, runnable Python projects.
Project 32 — Understanding LLMs and Tokens
32.1 — Traditional ML vs Generative AI
Before writing code, let's establish the fundamental difference.
Traditional Machine Learning	Generative AI
Learns patterns from data to make predictions	Learns patterns from data to generate new content
Classification, regression, clustering	Text, images, code, audio generation
Typically produces labels or numerical predictions	Can produce human-like responses and other content
Example: Predict house prices	Example: Generate an answer using an LLM

Example:

Traditional ML:

Input: House size, location, bedrooms.

Output: Predicted price = ₹85 lakh.

Generative AI:

Input: "Explain why house prices increase in Mumbai."

Output: A natural-language explanation.

An LLM (Large Language Model) is a type of Generative AI model trained to understand and generate language.

32.2 — What is a Token?
An LLM does not directly process sentences as humans see them. Text is first divided into smaller units called tokens.

A token can be:
- A complete word.
- Part of a word.
- A punctuation mark.
- A space or other text unit, depending on the tokenizer.
For example, the sentence:
I love learning Python.


Might be represented as tokens resembling:
["I", " love", " learning", " Python", "."]


This is illustrative; actual token boundaries depend on the model's tokenizer.

32.3 — Let's experiment with actual tokenization
We'll use the tiktoken library, which provides tokenization for OpenAI models.

Step 1. Install the dependency

From your project root:
uv add tiktoken
i.e.
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>uv add tiktoken

Step 2. Create a file

04_python_engineering/32_tokenization.py

Step 3. Write this code
"""