"""
Mocking an external API
We already have get_weather() making a real HTTP request. 
Now we'll test the same function without contacting the internet.

Create:

04_python_engineering/27_test_mocking.py

Add:
"""
"""
from unittest.mock import patch
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load the real API module
api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


# Replace the real httpx.get call with a mock
with patch("httpx.get") as mock_get:

    mock_get.return_value.json.return_value = {
        "current_condition": [
            {"temp_C": "32"}
        ]
    }

    data = api.get_weather("Mumbai")

    print(data["current_condition"][0]["temp_C"])
    print("API calls:", mock_get.call_count)
"""
r"""
uv run python .\04_python_engineering\27_test_mocking.py

Understand what happened
1. patch("httpx.get") temporarily replaces the real HTTP GET function.
2. mock_get.return_value.json.return_value defines the fake JSON response.
3. api.get_weather("Mumbai") executes your actual weather function.
4. But instead of contacting wttr.in, it receives the predefined response.
Important: Your actual get_weather() function is executing. Only its external HTTP dependency is mocked.
Knowledge check
When you execute:
data = api.get_weather("Mumbai")



while the patch is active, which statement is correct?

A. The real wttr.in API is contacted.

B. The actual get_weather() function executes, but httpx.get() is replaced by a mock.

C. Neither function executes.

D. The mock replaces the entire get_weather() function.

Correct — B
Exactly! This is the fundamental concept of mocking.
- api.get_weather() is the real function.
- httpx.get() is temporarily replaced by a mock.
- No real HTTP request is made.
- Your function receives the simulated response.
Next concept: side_effect
So far, our mock returns the same predefined response every time.

But what if we want different behaviour?

For example:
- Mumbai → 32°C
- London → 12°C
- Invalid city → raise an exception
We can use side_effect.

Create a small experiment in 27_test_mocking.py:
"""
"""
from unittest.mock import Mock

api = Mock()

def fake_weather(city):
    if city == "Mumbai":
        return {"temperature": 32}
    elif city == "London":
        return {"temperature": 12}
    else:
        raise ValueError("City not found")


api.get_weather.side_effect = fake_weather

print(api.get_weather("Mumbai"))
print(api.get_weather("London"))

try:
    print(api.get_weather("Delhi"))
except ValueError as e:
    print(e)
"""
"""
Expected output:
{'temperature': 32}
{'temperature': 12}
City not found


Understand the difference
Property	Purpose
return_value	Returns a predefined value
side_effect	Executes custom behaviour, returns different values or raises exceptions

Knowledge check
If you configure:


api.get_weather.side_effect = [
    {"temperature": 32},
    {"temperature": 12},
    ValueError("API failed")
]
"""
"""
from unittest.mock import Mock

api = Mock()

api.get_weather.side_effect = [
    {"temperature": 32},
    {"temperature": 12},
    ValueError("API failed")
]

for city in ["Mumbai", "London", "Delhi", "Pune"]:
    try:
        result = api.get_weather(city)
        print(city, result)

    except Exception as e:
        print(city, type(e).__name__, e)
"""
"""
type(e).__name__ prints the clean name of the error class (like ValueError), 
while e prints the custom error message inside it (like API failed).

1. Mumbai {'temperature': 32} (1st item in side_effect)
2. London {'temperature': 12} (2nd item in side_effect)
3. Delhi ValueError API failed (3rd item in side_effect — type(e).__name__ gives ValueError, and e gives API failed)
4. Pune StopIteration (4th call runs out of items in side_effect! 
Python raises a built-in StopIteration error, which has no message text, 
so e is blank and type(e).__name__ is the only reason you know what went wrong!)

Notice something interesting: the mock doesn't use the city argument to decide the result. 
It simply consumes the next item in the sequence.
3. Three ways to use side_effect
Assignment	Behaviour
side_effect = [10, 20, 30]	Returns successive values
side_effect = ValueError()	Raises that exception on every call
side_effect = some_function	Executes that function on every call

Suppose you write:
api.get_weather.side_effect = ValueError("API unavailable")



What happens if you call api.get_weather("Mumbai") three times?

A. First call raises ValueError; next two return None.

B. All three calls raise ValueError.

C. First call returns ValueError as a normal object.

D. Only the third call raises ValueError.

Exactly! When side_effect is assigned an exception object, every call raises that exception.

api.get_weather.side_effect = ValueError("API unavailable")

api.get_weather("Mumbai")  # Raises ValueError
api.get_weather("London")  # Raises ValueError
api.get_weather("Delhi")   # Raises ValueError

Unlike a list of outcomes, this exception configuration does not get exhausted.
Next concept: patch() with side_effect
Let's connect this to your real weather API.

In 27_test_mocking.py, use:
"""
"""
from unittest.mock import patch
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


def fake_weather_response(url, timeout):
    if "Mumbai" in url:
        return MockResponse({"current_condition": [{"temp_C": "32"}]})
    elif "London" in url:
        return MockResponse({"current_condition": [{"temp_C": "12"}]})
    else:
        raise ConnectionError("Weather service unavailable")


class MockResponse:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass


with patch("httpx.get", side_effect=fake_weather_response) as mock_get:

    for city in ["Mumbai", "London", "Delhi"]:
        try:
            data = api.get_weather(city)
            print(city, data["current_condition"][0]["temp_C"])

        except ConnectionError as e:
            print(city, e)

    print("API calls:", mock_get.call_count)
"""
"""
This script tests your get_weather function from 27_real_api.py without 
making any real internet requests by intercepting httpx.get and replacing it with a fake response.
Here is a breakdown of what each section does:

1. Dynamic File Import

api_path = Path(__file__).with_name("27_real_api.py")
spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)

Because 27_real_api.py starts with a number, 
Python's normal import statement fails. These four lines find the file next to your 
current script and load it into the api variable so you can call api.get_weather(city).

2. Fake HTTP Response (MockResponse & fake_weather_response)

class MockResponse:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass

Your real get_weather function expects httpx.get() to return an object that 
has .raise_for_status() and .json() methods. MockResponse mimics that exact structure 
using fake dictionary data.
fake_weather_response(url, timeout) acts as a fake server:
• If "Mumbai" or "London" is in the requested URL, it returns a MockResponse 
shaped just like the wttr.in JSON structure.
• For any other city (like "Delhi"), it simulates a network failure by 
raising a ConnectionError.

3. Intercepting httpx.get with patch

with patch("httpx.get", side_effect=fake_weather_response) as mock_get:

• patch("httpx.get", ...): Temporarily replaces the real httpx.get function inside 
your with block. Whenever api.get_weather(city) tries to call httpx.get(url, timeout=...), 
Python secretly calls fake_weather_response(url, timeout) instead.
• as mock_get: Gives you a tracker object that records how many times the fake function 
was called and with what arguments.
• Once the with block ends, httpx.get automatically reverts back to normal.

4. Running the Loop & Output

The loop calls api.get_weather(city) three times and prints:

Mumbai 32
London 12
Delhi Weather service unavailable
API calls: 3

• Mumbai & London succeed using the fake data and extract temp_C.
• Delhi triggers your ConnectionError, which is caught by the except block.
• mock_get.call_count confirms that httpx.get was triggered 3 times—all locally, 
instantly, and offline.

Notice that:
- Your real get_weather() function executes.
- The real internet request is replaced.
- Different cities produce different simulated responses.
- Delhi simulates a connection failure.

second approach using Mock(). 
It is simpler, more practical and closer to how you'll write tests in real-world AI applications.

Since our goal is to get you comfortable with Python engineering and then move to RAG, 
LLMs and Agentic AI, I don't want to spend unnecessary time building custom classes when an existing mocking tool does the job.

However, let's understand one important detail.
1. Comparing the two approaches
Aspect	Custom MockResponse class	Built-in Mock()
Code required	More	Less
Flexibility	High	High
Realistic response simulation	Yes	Yes
Suitable for our learning	Not necessary here	Recommended

The custom class is useful when you specifically want to practise writing classes or simulate complex response behaviour. But that's not our current objective.
2. Our recommended implementation
Let's use this version in 27_test_mocking.py.

Your reasoning is good, and I agree with the main point: we should test the actual get_weather() function, not replace it with a mock.

However, there is one important distinction.
1. Your MockResponse approach
Your code does exactly what we want for this exercise:
with patch("httpx.get", side_effect=fake_weather_response) as mock_get:



Here's what happens:
1. api.get_weather("Mumbai") calls the actual function from 27_real_api.py.
2. That function executes its original URL construction.
3. It calls httpx.get().
4. patch() intercepts that HTTP call and supplies our simulated response.
5. The original function executes raise_for_status() and response.json() on the supplied response.
6. The actual function returns the resulting data.
So, we are testing our original application logic without making a real network request.
2. Does using Mock() change that?
No. This is the important correction.

When we use:
fake_response = Mock()fake_response.json.return_value = {    "current_condition": [{"temp_C": "32"}]}



We are still calling the actual api.get_weather() function.

The only difference is how we simulate the HTTP response:
Your approach	Using Mock()
Creates a custom MockResponse class	Creates a mock response object
Implements json() and raise_for_status()	Configures mock methods
Actual get_weather() executes	Actual get_weather() executes
No real network request	No real network request

Both approaches test the original function.
3. Which approach should we use?
My recommendation
 Keep your MockResponse approach for this exercise.

I particularly like that it explicitly implements the two methods your production code expects:
- json()
- raise_for_status()
One improvement: your custom response currently makes raise_for_status() do nothing, so it doesn't test HTTP error handling. We can add that later.
4. The bigger picture
There are two different types of testing:
- Unit testing with mocks: Test your application logic without depending on an external service.
- Integration testing with a real API: Test whether your code communicates correctly with the actual external service.
We need both. Mocking doesn't replace real API testing; it makes our tests predictable, fast and independent of network availability.

One question: In your current implementation, which part is being replaced by patch()?

A. The entire get_weather() function.

B. Only the httpx.get() network call.

C. Both get_weather() and httpx.get().

"""
"""
from unittest.mock import Mock, patch

from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load the real API module
api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


# Define different simulated API responses
def fake_weather_response(url, timeout):

    fake_response = Mock()

    fake_response.raise_for_status.return_value = None

    if "Mumbai" in url:
        fake_response.json.return_value = {
            "current_condition": [{"temp_C": "32"}]
        }

    elif "London" in url:
        fake_response.json.return_value = {
            "current_condition": [{"temp_C": "12"}]
        }

    else:
        raise ConnectionError("Weather service unavailable")

    

    return fake_response


# Replace actual HTTP request with mock
with patch("httpx.get", side_effect=fake_weather_response) as mock_get:

    for city in ["Mumbai", "London", "Delhi"]:

        try:
            data = api.get_weather(city)
            temperature = data["current_condition"][0]["temp_C"]

            print(city, temperature)

        except ConnectionError as e:
            print(city, e)

    print("API calls:", mock_get.call_count)

from unittest.mock import Mock, patch
import httpx

fake_response = Mock()
fake_response.status_code = 500

fake_response.raise_for_status.side_effect = httpx.HTTPStatusError(
    "Internal Server Error",
    request=Mock(),
    response=fake_response
)

with patch("httpx.get", return_value=fake_response):
    try:
        api.get_weather("Mumbai")
    except httpx.HTTPStatusError as e:
        print("HTTP Error:", e.response.status_code)
"""
"""

Why this works:
- raise_for_status.return_value = None simulates a successful HTTP status check.
- json.return_value = {...} provides the simulated API response.
- return fake_response sends this response back to your actual get_weather() function.
One small distinction: Delhi raises ConnectionError directly in your simulated function,
 rather than returning an HTTP error response. We'll handle HTTP 500 separately.

 This explanation breaks down how Mock() mimics a successful web request versus a broken internet connection, and why a server crash (HTTP 500) works differently from a network outage.
Here is what each bullet point means in plain English:

1. Simulating a Healthy API Response (Mumbai & London)

When your real get_weather() function uses httpx.get(), it expects a response object that can do two things: check if the request succeeded, and unpack the JSON data.
• raise_for_status.return_value = None: In httpx, .raise_for_status() checks if the HTTP status code
 is okay (like 200 OK). When everything is fine, it returns None and moves on. 
 Setting .return_value = None tells your fake response to act like the server answered with 200 OK.
• json.return_value = {...}: Tells the fake response what weather dictionary to hand over when your
 code runs response.json().
• return fake_response: Hands this fully prepared "fake envelope" back to your real get_weather() 
function so your code can extract the temperature.

2. Why Delhi (ConnectionError) is Different from an HTTP 500 Error

There are two totally different ways an API call can fail in the real world:

Failure Type	Real-World Analogy	What Happens in Python / httpx
ConnectionError (Delhi)	Your Wi-Fi is down, or the server is completely unplugged.	
httpx.get() crashes immediately before getting any reply, raising ConnectionError.
HTTP 500 Error	You reached the server, and it replied with "500 Internal Server Error".	
httpx.get() succeeds and returns a response object! It only fails later when your code 
calls response.raise_for_status(), which then raises an HTTPStatusError.

Because Delhi uses raise ConnectionError(...), it tests what happens when the network drops 
completely. Testing an HTTP 500 error requires returning a fake_response
 whose .raise_for_status.side_effect
 raises an HTTPStatusError—which is why the note says you will handle HTTP 500 separately.

 Let's take a big step back and forget all the confusing code terms for a second. Imagine you are ordering a pizza over the phone.

The Pizza Analogy (How get_weather works)

When your Python code asks a website for the weather (get_weather), it does two simple steps:
1. Step 1: Make the phone call (httpx.get) — You dial the pizza shop.
2. Step 2: Check the order (raise_for_status) — The shop answers, and you check if they actually gave you a pizza or if they said, "Sorry, our oven exploded!"

Why are there two different kinds of errors?

When something goes wrong in real life, it breaks at either Step 1 or Step 2:
• Error Type A: ConnectionError (The phone line is dead)
	• You dial the number, and nothing happens—no ring, no voice, no connection.
	• This happens at Step 1. Your Wi-Fi is off, or the website doesn't exist. You never even got to talk to the server.
• Error Type B: HTTP 500 (The oven exploded)
	• You dial the number, and the manager actually picks up the phone (so Step 1 worked!).
	• Then the manager says, "Error 500: Our kitchen crashed, we can't make your food."
	• This happens at Step 2. You did connect to the website, and the website sent back a response—it's just a bad response saying the server broke.

Why do we test them separately?

Because your code needs to know how to handle both situations without crashing unexpectedly:
1. Test 1 (What you already wrote): Pretend the internet is dead (ConnectionError) and check if your code handles it nicely.
2. Test 2 (The "separate" test): Pretend the website answered, but said "Error 500" (HTTPStatusError), and check if your code catches that too.

What is Mock doing in all of this?

When you run tests on your laptop, you don't want to rely on real websites (because real websites might be slow, or your Wi-Fi might be off).
So Mock is just a stunt double for the internet:
• For Mumbai, the stunt double says: "Here is 32°C!"
• For Delhi, the stunt double pretends the phone line is dead (ConnectionError).
• In a separate test, the stunt double picks up the phone and says: "Error 500, our server crashed!"
Your real get_weather function doesn't know it's talking to a stunt double—so you get to safely practice and test how your code reacts to every situation!
Does the pizza shop analogy make the difference between ConnectionError and HTTP 500 clearer? If you'd like, share your 27_real_api.py file and we can walk through it line by line together.


This explicitly represents a successful HTTP response. It isn't strictly necessary 
because an unconfigured Mock method returns another Mock, but explicit configuration makes 
the test easier to understand.
What you have learned
- patch() replaces a dependency temporarily.
- side_effect can provide different responses based on input.
- Mock() simulates an external object's behaviour.
- The original application function continues executing.
- call_count verifies how many times the dependency was called.

- raise_for_status.return_value = None simulates a successful HTTP status check.
- json.return_value = {...} provides the simulated API response.
- return fake_response sends this response back to your actual get_weather() function.
One small distinction: Delhi raises ConnectionError directly in your simulated function, rather than returning an HTTP error response. 
We'll handle HTTP 500 separately.
Expected output:
Mumbai 32
London 12
Delhi Weather service unavailable
API calls: 3


3. Understand two important lines
First:
fake_response.json.return_value = {    "current_condition": [{"temp_C": "32"}]}



This configures the mock's json() method to return our predefined dictionary.

Second:
fake_response.raise_for_status()



Your real get_weather() function calls this method. Because fake_response is a Mock object, the method call succeeds without doing anything by default.

One qualification: if we want to simulate an HTTP error, we must explicitly configure raise_for_status()
 to raise an exception.

 We pass request=Mock() and response=fake_response because httpx.HTTPStatusError refuses to be created unless you hand it both a request object and a response object.
Think of httpx.HTTPStatusError like an official accident report form. The httpx library designed this error class with two mandatory blank boxes that must be filled out whenever you create it:
1. request=... ("What were you asking for?")
	• Even though fake_response already exists, it only represents the reply coming back from the server—it does not automatically contain the outgoing question (the HTTP request) that you sent.
	• Since your except block doesn't care about the details of the outgoing request, passing a blank Mock() is the fastest way to fill that required box without building a real httpx.Request object.
2. response=fake_response ("What did the server reply with?")
	• You already created fake_response (with .status_code = 500), so you attach it right here.
	• That is the exact reason your except block at the bottom can read e.response.status_code and print HTTP Error: 500! If you had passed a blank Mock() here instead of fake_response, e.response.status_code wouldn't be 500.

How the whole flow connects

1. with patch("httpx.get", return_value=fake_response): tells your api.get_weather("Mumbai") function: "Pretend the server answered with fake_response."
2. Inside get_weather(), your code runs response.raise_for_status().
3. That triggers the httpx.HTTPStatusError carrying your fake_response inside e.response.
4. Your except httpx.HTTPStatusError as e: catches it and prints HTTP Error: 500.


4. How we'll manage the remaining topics
I suggest we keep Project 27 focused and efficient.
Topic	Priority
Mock() and return_value	Completed
side_effect	Completed
patch() with real API function	In progress
Mocking API exceptions and timeouts	Important
assert_called_once_with() and related assertions	Important
Mocking LLM API calls	Very important
Advanced mocking features	Skip for now



After that, we'll move to Project 28 — Advanced OOP, then complete the remaining Python engineering topics before starting RAG and Agentic AI.

One guiding principle: Learn enough mocking to confidently test external API integrations, database calls and LLM interactions. We don't need to become experts in the mocking library before moving to GenAI.

Let's continue with this simpler Mock() approach.

Let's continue.
Project 27 — Next: Verifying mock calls
So far, we've checked what the mock returns. 
But in real testing, we also need to verify whether the function was called correctly.

Python provides useful mock assertions.

Add this experiment to 27_test_mocking.py:
"""
"""
from unittest.mock import Mock

api = Mock()

api.get_weather.return_value = {"temperature": 32}

result = api.get_weather("Mumbai")

# Verify how the mock was called
api.get_weather.assert_called_once_with("Mumbai")

print(result)
print("Call verified successfully!")

"""
"""
Mock() invents .get_weather on the spot the moment you type it.
Think of Mock() like a magic blank actor who will pretend to have whatever skill you ask for:
1. api = Mock(): Creates an empty, flexible "actor" object that has no real methods yet.
2. api.get_weather.return_value = {"temperature": 32}: The very instant Python sees .get_weather, 
Mock automatically creates a fake .get_weather method inside itself and sets what it should hand 
back ({"temperature": 32}).
3. result = api.get_weather("Mumbai"): Calls that newly invented fake method, 
ignores "Mumbai", and hands you {"temperature": 32}

Yes, you are completely right—in that 4-line snippet, it is not running or checking your original function at all.
That small api = Mock() snippet is just an isolated sandbox example to show how Mock works by itself.

Why we mock in real tests (and how your earlier patch script was different)

In real testing, you never mock the function you are trying to test. Instead, you run your real function and only mock the outside dependency (like the internet call httpx.get).
Compare the two approaches from your messages:
1. The small Mock() example (Testing nothing):
	• You replaced api itself with Mock().
	• Nothing from your real code ran—it just handed back the fake dictionary you gave it.
2. Your earlier with patch("httpx.get", ...) script (Testing your real code):
	• You called your real api.get_weather(city) function from 27_real_api.py.
	• Only httpx.get (the internet request) was faked.
	• Because your real get_weather code actually executed, that test genuinely verified that your function:
		• Built the right URL with the city name.
		• Called response.raise_for_status() and response.json().
		• Extracted data["current_condition"][0]["temp_C"] properly.
		• Handled a ConnectionError when the server failed.
Rule of thumb: Always run your own code for real, and only mock things outside your control (external APIs, databases, or system clocks).

Four useful assertions
Assertion	What it checks
assert_called()	Was the mock called at least once?
assert_called_once()	Was it called exactly once?
assert_called_with("Mumbai")	Was its most recent call made with Mumbai?
assert_called_once_with("Mumbai")	Was it called exactly once with Mumbai?

Experiment
Change:
result = api.get_weather("Mumbai")



to:
result = api.get_weather("Mumbai")
result = api.get_weather("London")



Keep:
api.get_weather.assert_called_once_with("Mumbai")



Now it will fail because the mock was called twice.

Which assertion checks that it was called exactly three times?

A. assert_called()

B. assert_called_once()

C. assert_called_with("Delhi")

D. assert mock.call_count == 3

There is another useful assertion:
api.get_weather.assert_any_call("Mumbai")



This checks whether the mock was called with Mumbai at least once, 
regardless of how many other calls happened.

Project 27 — Next: Mocking API failures
Let's simulate a real API timeout without actually waiting for the API.
"""

"""
Let's replace the previous experiments with one clean, 
complete version of 04_python_engineering/27_test_mocking.py.

This version covers:
1. Successful API responses for Mumbai and London.
2. Connection error for Delhi.
3. HTTP 500 server error.
4. API timeout.
"""


from unittest.mock import Mock, patch
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import httpx

# Load the actual API module
api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


# 1. Simulate successful responses and connection error
def fake_weather_response(url, timeout):

    fake_response = Mock()
    fake_response.raise_for_status.return_value = None

    if "Mumbai" in url:
        fake_response.json.return_value = {
            "current_condition": [{"temp_C": "32"}]
        }

    elif "London" in url:
        fake_response.json.return_value = {
            "current_condition": [{"temp_C": "12"}]
        }

    else:
        raise ConnectionError("Weather service unavailable")

    return fake_response


print("\n--- Successful responses and connection error ---")

with patch("httpx.get", side_effect=fake_weather_response) as mock_get:

    for city in ["Mumbai", "London", "Delhi"]:

        try:
            data = api.get_weather(city)
            temperature = data["current_condition"][0]["temp_C"]
            print(city, temperature)

        except ConnectionError as e:
            print(city, e)

    print("API calls:", mock_get.call_count)


# 2. Simulate HTTP 500 server error
print("\n--- HTTP 500 error ---")

fake_response = Mock()
fake_response.status_code = 500

fake_response.raise_for_status.side_effect = httpx.HTTPStatusError(
    "Internal Server Error",
    request=Mock(),
    response=fake_response
)

with patch("httpx.get", return_value=fake_response):
    try:
        api.get_weather("Mumbai")

    except httpx.HTTPStatusError as e:
        print("HTTP Error:", e.response.status_code)


# 3. Simulate API timeout
print("\n--- API timeout ---")

with patch(
    "httpx.get",
    side_effect=httpx.TimeoutException("API request timed out")
):
    try:
        api.get_weather("Mumbai")

    except httpx.TimeoutException as e:
        print("Timeout Error:", e)

r"""
Run it from your project root folder in the VS Code terminal.
Step 1. Save the file
Save the complete code as:

04_python_engineering/27_test_mocking.py

Make sure 27_real_api.py is also present in the same folder.
Step 2. Open the VS Code terminal
Press `Ctrl + `` (backtick).

Check that your terminal is at:
C:\Users\hp\Documents\Austria\Advanced_python_learning


Step 3. Run this command
python .\04_python_engineering\27_test_mocking.py


Step 4. Check the output
You should see the four experiments:
- Successful responses
- Connection error
- HTTP 500 error
- API timeout
Note: This version uses mocked responses, so it does not make actual weather API requests.
"""

"""

We should use pytest to verify the real get_weather() function, not just demonstrate mocking.

We deliberately used mocks first to learn how to test without depending on an external service. 
Now let's create a separate test file that makes actual requests to wttr.in.

We'll keep both:
- 27_test_mocking.py — tests using mocked API responses.
- test_27_real_api.py — pytest tests using the actual weather API.
This will help you understand the difference between unit testing and integration testing.
Step 1. Create a new file
Inside 04_python_engineering, create:

test_27_real_api.py
Step 2. Add this code
"""