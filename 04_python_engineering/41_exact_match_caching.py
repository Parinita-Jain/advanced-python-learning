# Exact-match caching

response_cache = {}


def get_cached_response(query):

    query = query.strip().lower()

    if query in response_cache:
        print("Cache HIT")
        return response_cache[query]

    print("Cache MISS")
    return None


def store_response(query, answer):

    query = query.strip().lower()

    response_cache[query] = answer


def main():

    query = "How often should employees change their passwords?"

    # First attempt
    answer = get_cached_response(query)

    if answer is None:
        print("Generating answer...")
        
        # Simulate an LLM response; no API call
        answer = "Employees must change passwords every 90 days."

        store_response(query, answer)

    print("Answer:", answer)

    print("\n--- Second attempt ---")

    # Same question again
    answer = get_cached_response(query)

    if answer is None:
        print("Generating answer...")
        
    print("Answer:", answer)


if __name__ == "__main__":
    main()

r"""

Step 2 — Run the file
python 04_python_engineering/41_exact_match_caching.py
Expected behaviour
First attempt
Cache MISS
- Generates a simulated answer.
- Stores the question and answer.
  
  Second attempt
  Cache HIT
- Finds the same question in the dictionary.
- Returns the stored answer.
- No generation required.
Notice: We are simulating the LLM response. There are no Groq API calls.

Run it and share your output. We'll examine how the dictionary works before moving forward.
"""

r"""
Actual answer--
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/41_exact_match_caching.py
Cache MISS
Generating answer...
Answer: Employees must change passwords every 90 days.

--- Second attempt ---
Cache HIT
Answer: Employees must change passwords every 90 days.
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""

r"""
Perfect! Working correctly


Your output demonstrates the two fundamental cache operations:
- Cache MISS: The question wasn't found, so the application generated an answer and stored it.
- Cache HIT: The same question was found, so the stored answer was returned without generation.
Step 2 — Understand what is happening internally
Your dictionary initially looks like this:
response_cache = {}
After the first query, it becomes:
response_cache = {    "How often should employees change their passwords?":    "Employees must change passwords every 90 days."}
The important statement is:
response_cache[query] = answer
It stores the query as the dictionary key and the generated answer as its value.
Step 3 — Test exact matching
Now change your query to this:
query = "What is the password rotation frequency?"
Run the program again.

Question: Do you expect a cache HIT or a cache MISS? Remember, the dictionary starts empty every time you execute this script.

Tell me your prediction before running it.

"""
"""
It will be a Cache MISS because Python dictionary keys are compared using exact equality.

These two strings are different:
"How often should employees change their passwords?""What is the password rotation frequency?"
Even though they have the same meaning, Python doesn't understand semantic similarity when comparing dictionary keys.
One important distinction
Your current cache also has another limitation: it exists only in memory.

Every time you restart the Python script:
response_cache = {}
The dictionary becomes empty again.

Later, we'll explore persistent caching, where cached responses survive application restarts.
Next exercise
Let's test a small improvement to exact-match caching.

Suppose someone enters:
How often should employees change their passwords?
and another person enters:
how often should employees change their passwords?
Should these produce a cache HIT or MISS with your current implementation?

Think about Python string comparison.
"""

"""
Python strings are case-sensitive, so these are different dictionary keys:
"How often should employees change their passwords?""how often should employees change their passwords?"



Therefore, your current implementation produces a Cache MISS.
Step 4 — Improve exact-match caching with normalisation
We can make caching more robust by normalising the query before storing or searching it.

Modify your get_cached_response() and store_response() functions:
"""
"""
Now:
- strip() removes leading and trailing spaces.
- lower() converts everything to lowercase.

query1 = "How often should employees change their passwords? "
query2 = "How often should employees change their passwords?"

print(query1.strip().lower() == query2.strip().lower())

Above technique is called as  query normalisation.

One limitation to understand
Your current normalisation handles:
- Uppercase and lowercase differences.
- Leading and trailing spaces.
But consider:
How often should employees change their passwords?
How often should employees change their passwords ?
The second query has a space before the question mark.

Your current strip().lower() will not make these identical.

We could improve normalisation further by removing unnecessary whitespace and standardising punctuation, but let's not overcomplicate exact-match caching.
Next step — Test your implementation
Make these three changes to your test queries, one at a time:
1. Change only the letter casing.
2. Add leading and trailing spaces.
3. Change the wording to "What is the password rotation frequency?"
Observe which produce HIT and which produce MISS.

Share your results. Then we'll move to persistent caching, followed by semantic caching using embeddings.
"""

"""
Let's move to Persistent Caching.

Until now, your cache used a Python dictionary. It worked, but there was one limitation: when the Python program stopped, all cached data disappeared.

Persistent caching solves this problem by storing cached responses on disk.

We'll use SQLite, a lightweight database built into Python. No additional package installation is required.
1. How persistent caching works
First execution
User query

Check SQLite database

Cache MISS
Generate answer and save it in SQLite.


Second execution — even after restarting Python
Same user query

Check SQLite database

Cache HIT
Retrieve stored answer. No LLM call.


2. Step 1 — Create a new Python file
Create:

04_python_engineering/42_persistent_caching.py

Add this code:
"""