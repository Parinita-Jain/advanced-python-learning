import tracemalloc

tracemalloc.start()

numbers = [i for i in range(1_000_000)]

current, peak = tracemalloc.get_traced_memory()

print("Current memory:", current / (1024 * 1024), "MB")
print("Peak memory:", peak / (1024 * 1024), "MB")

tracemalloc.stop()

r"""
Run:
python .\04_python_engineering\30_tracemalloc.py


You'll see memory consumption in MB. The exact values may vary.

Key concepts:
- tracemalloc.start() starts tracking Python memory allocations.
- get_traced_memory() returns current and peak traced memory.
- tracemalloc.stop() stops tracking.
Knowledge check
What does peak represent?

A. Memory currently being used.

B. Maximum traced memory usage since tracking started.

C. Total computer RAM.

D. Memory occupied only by the Python interpreter.
"""
"""
tracemalloc is important because it pinpoints exact lines of code causing hidden 
RAM spikes and memory leaks—which can silently crash long-running Python applications 
or trigger costly Out-Of-Memory (OOM) errors in production.
Unlike sys.getsizeof() (which only measures the outer shell of a single object), 
tracemalloc tracks total memory across your entire program over time, 
including temporary spikes (peak) that happen behind the scenes and disappear 
before a function finishes.

Why tracemalloc Matters in Agentic AI

Agentic AI workflows are uniquely prone to memory bloat 
compared to standard scripts because agents run in loops, handle massive text payloads, 
and maintain state. Specifically, tracemalloc helps catch four major bottlenecks:
1. Unbounded Conversation & State History: Agents append every user prompt, 
system thought, and tool output to a messages list. Over a 30-step agent loop, 
storing massive JSON tool responses in memory can quietly balloon RAM until the container crashes.
2. RAG & Document Chunking Spikes: When an agent ingests PDFs, 
splits text into thousands of chunks, and converts them into high-dimensional 
vector embeddings (lists of 1,536+ floats), peak memory can spike 5x–10x
 higher than your final stored data.
3. Tool Output Bloat: If an agent uses a web-scraping or SQL tool 
that accidentally pulls down a 50 MB raw HTML page or 
100,000 database rows into a Python variable before summarizing it,
tracemalloc exposes which tool call caused the surge.
4. Multi-User Concurrency Leaks: When running 50 agents simultaneously 
for different users on one server, small per-agent memory leaks (like unclosed sessions or cached large objects) multiply rapidly and crash the server.

Where to Use tracemalloc in an Agentic AI Pipeline

You do not leave tracemalloc running permanently in production 
(because tracking every memory allocation slows Python down by ~10–30%). 
Instead, wrap it around specific heavy steps during testing, benchmarking, and debugging:
• Around Document Ingestion & Embedding Pipelines: Measure peak memory when loading 
and chunking large files to decide if you need to switch from lists to generators 
(streaming chunks one by one).
• Around a Full Agent Execution Loop (agent.run()): Compare current memory before 
the agent starts and after it finishes. If current memory keeps climbing after every run, 
you have a memory leak (e.g., global caches or conversation histories never being cleared).
• Around Individual Agent Tools: Profile custom tools (like web scrapers, code interpreters, 
or CSV analyzers) to ensure a single bad tool call cannot consume all available server RAM.
• Using take_snapshot() for Line-by-Line Debugging: When peak memory is unexpectedly high, 
use snapshot = tracemalloc.take_snapshot() to print the exact .py filename and 
line number responsible for allocating the most RAM.

"""

"""
B. Maximum traced memory usage since tracking started.

Exactly.

Remember the distinction:
- current — memory currently allocated and tracked.
- peak — highest memory allocation recorded since tracking began.
Project 30 — Completed
You've covered:
Topic	What you learned
time.perf_counter()	Measure execution time
cProfile	Identify slow functions
sys.getsizeof()	Measure shallow object size
Generators	Process data lazily
tracemalloc	Track current and peak memory

Project 31 — Design Patterns
This is our final Python Engineering project before moving into GenAI and RAG.

We'll cover four patterns:
1. Factory — create objects without exposing creation logic.
2. Singleton — maintain a single shared instance.
3. Strategy — switch between different algorithms or implementations.
4. Observer — notify multiple components when an event occurs.
"""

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