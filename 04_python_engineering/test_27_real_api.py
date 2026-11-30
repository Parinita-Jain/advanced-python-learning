"""
We deliberately used mocks first to learn how to test without depending on an external service. Now let's create a separate test file that makes actual requests to wttr.in.

We'll keep both:
- 27_test_mocking.py — tests using mocked API responses.
- test_27_real_api.py — pytest tests using the actual weather API.
This will help you understand the difference between unit testing and integration testing.
Step 1. Create a new file
Inside 04_python_engineering, create:

test_27_real_api.py
Step 2. Add this code

"""


import pytest
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load the actual API module
api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


def test_real_weather_api():

    # This makes an actual request to wttr.in
    data = api.get_weather("Mumbai")

    # Verify the API response
    assert isinstance(data, dict)

    assert "current_condition" in data

    assert isinstance(data["current_condition"], list)

    assert len(data["current_condition"]) > 0

    current = data["current_condition"][0]

    assert "temp_C" in current

    # Verify that temperature is numeric
    assert float(current["temp_C"])

    print("Actual Mumbai temperature:", current["temp_C"], "°C")

r"""
to run - 
python -m pytest -v -s .\04_python_engineering\test_27_real_api.py
Why these options?
- -v: Shows the individual test name and result.
- -s: Displays the print statement.
- The final argument specifies which test file to execute.
Step 4. Expected output
Your actual temperature will vary, but the result should look something like:
04_python_engineering/test_27_real_api.py::test_real_weather_api PASSED

Actual Mumbai temperature: 31 °C

========================= 1 passed =========================


Real API integration test
This test actually contacts wttr.in. It does not use Mock or patch.

One important point: We don't check whether Mumbai's temperature equals 31°C 
because weather changes. We check whether the API returns valid, usable data.
Why we need both types of tests
Mock testing	Real API testing
No internet required	Internet required
Predictable responses	Actual responses
Tests application logic	Tests real API integration
Fast and repeatable	Can fail due to network/API availability

Also, 27_test_mocking.py is not automatically discovered by pytest because its filename 
doesn't match pytest's default naming convention. That's another reason we're creating 
test_27_real_api.py.

Run this and tell me whether pytest reports 1 passed or an error.
"""

"""
Difference between 27_test_mocking.py and test_27_real_api.py is ----

The first script (test_real_weather_api) is an integration test, while the second script (using Mock and patch) is a unit test.

1. Unit Testing vs. Integration Testing


Feature	Unit Testing (Your 2nd Script)	Integration Testing (Your 1st Script)
What it tests	Your code in isolation. It fakes external services (httpx.get) using Mock and patch.	How your code works with real external systems. It sends a live request over the internet to wttr.in.
Speed	Instant (milliseconds).	Slow (depends on network speed and server response).
Reliability	100% predictable. Passes even if your Wi-Fi is off or wttr.in is down.	Can fail unpredictably if the internet drops or the third-party website changes its format.
Best for	Testing edge cases (HTTP 500 crashes, timeouts, broken connections).	Verifying that the live external API still responds with the structure your code expects.


2. Which script is which?

• Script 1 (def test_real_weather_api():) = Integration Test. 
It makes an actual HTTP call to wttr.in and checks the live JSON structure coming back from the internet.
• Script 2 (with patch("httpx.get", ...):) = Unit Test. It intercepts httpx.get so zero network 
traffic leaves your computer, testing only how api.get_weather() reacts to simulated responses and errors.

3. What if we want to do in REAL what we did in mocking?

To test real errors (connection failures, HTTP 500s, and timeouts) without using Mock, 
you have to point your code at real URLs or local servers that deliberately trigger those failures:
1. Real Success (Mumbai / London): Call the live https://wttr.in endpoint just like Script 1.
2. Real ConnectionError: Call an invalid domain or closed local port 
(such as http://localhost:9999 or https://this-domain-does-not-exist-12345.com) so your 
operating system genuinely fails to connect.
3. Real HTTP 500 Error: Use a testing service designed to return specific status codes, 
such as https://httpbin.org (which actually sends back a real 500 Internal Server Error).
4. Real Timeout (TimeoutException): Call a slow endpoint like https://httpbin.org while setting a 
short timeout in your code (e.g., httpx.get(url, timeout=1.0)), causing httpx to genuinely time out 
after 1 second.
(Note: Because httpbin.org is a public website that can occasionally be slow or down itself, 
developers usually spin up a tiny local test server using 
pytest-httpserver when they want real HTTP calls during tests without relying on the public internet.

"""

r"""
why 1 is ran like 
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
python .\04_python_engineering\27_test_mocking.py  
and another one like - 
python -m pytest -v -s .\04_python_engineering\test_27_real_api.py

The two files are run differently because 27_test_mocking.py is written as a plain Python script with print() statements, while test_27_real_api.py is written as a pytest test file using def test_...() functions and assert statements.
Here is why each command is required for its file:

1. Why 27_test_mocking.py runs with python ...

• How it's written: All of its code sits loose at the top level of the file (not inside a def test_...(): function) and uses print() to show you what happened.
• What happens with python: Python reads the file from top to bottom and executes those top-level lines immediately.
• Why pytest wouldn't find tests in it: pytest only looks for files starting with test_ (or ending with _test.py) and functions starting with def test_. Since 27_test_mocking.py starts with 27_ and has no test_ functions, pytest would say "collected 0 items".

2. Why test_27_real_api.py runs with python -m pytest -v -s ...

• How it's written: Its code is wrapped inside def test_real_weather_api(): and uses assert statements instead of print().
• What happens if you run plain python: Nothing! Python just defines the test_real_weather_api function in memory and exits without ever calling it.
• What python -m pytest -v -s does:
	• python -m pytest: Launches the pytest test runner using your active virtual environment (advanced-python-learning).
	• -v (verbose): Prints the full name of each test function and whether it PASSED or FAILED.
	• -s (capture=no): Tells pytest not to hide your print("Actual Mumbai temperature: ...") output (by default, pytest hides print() statements for passing tests).

Summary Comparison


File	Naming Convention	Structure Inside	How to Run It
27_test_mocking.py	Plain script (27_...)	Top-level code + print()	python <file>
test_27_real_api.py	Pytest file (test_...)	def test_...(): + assert	python -m pytest -v -s <file>

(Note: Once you convert 27_test_mocking.py to use def test_...() functions and assert statements and rename it to test_27_mocking.py, 
you can run both files with a single python -m pytest -v -s command!)

Would you like me to convert 27_test_mocking.py into a proper pytest file 
so you can run all your unit and integration tests together with one pytest command?


yes

Here is your mocking script converted into a proper pytest file.

Step 1: Rename your file

Rename 27_test_mocking.py to test_27_mocking.py so pytest automatically discovers it.

Step 2: Replace the contents of test_27_mocking.py

Notice how the try...except blocks and print() statements are replaced with assert 
and pytest.raises(...), and each scenario is separated into its own def test_...() function:
python

"""

"""
Great! Your real API pytest test passed. That confirms your get_weather() function can successfully communicate with the external weather service and process its response.

Let's finish Project 27 with something directly relevant to your GenAI and RAG work: mocking LLM API calls.
Project 27 — Mocking an LLM API call
Imagine your RAG application sends a question to an LLM and receives an answer. During testing, we don't want to make an actual LLM API call every time.

We'll simulate the OpenAI client response.
Step 1. Create a file
04_python_engineering/27_mock_llm.py
"""

"""

Yes—any test that makes a live network request to an external API, database, or service is an integration test (or end-to-end test), never a unit test.
A true unit test must test your code in complete isolation, meaning it runs entirely in memory without touching the network, a real database, or the file system.

How the different test types fit together


Test Type	Talks to Real External Systems?	What It Actually Verifies
Unit Test	No (Everything outside your function is mocked)	Your internal logic—URL building, parsing JSON, and handling errors like ConnectionError or HTTP 500.
Integration Test	Yes (Hits a real external API, database, or local server)	That your code and the external service actually speak the same language and connect properly.
End-to-End (E2E) Test	Yes (Runs the entire app from user input to live backend)	That the whole system works together from start to finish as a real user would experience it.


Why teams keep both

• Unit tests act as your fast safety net—you run hundreds of them in less than a second every time you edit your code, even on an airplane with no Wi-Fi.
• Integration tests act as your reality check—you run them less often (such as before deploying) to confirm that external websites like wttr.in haven't changed their URLs or JSON fields behind your back.


"""