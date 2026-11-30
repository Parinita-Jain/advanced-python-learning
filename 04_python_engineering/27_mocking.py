from unittest.mock import Mock

# Create a mock object
api = Mock()

# Define its fake response
api.get_weather.return_value = {
    "city": "Mumbai",
    "temperature": 32,
    "condition": "Sunny"
}

# Call the mocked function
result = api.get_weather("Mumbai")

print(result)
print(api.get_weather.call_count)
print(api.get_weather.call_args)


result2 = api.get_weather("Pune")

print(result2)
print(api.get_weather.call_count)
print(api.get_weather.call_args)

r"""

3. Run it
uv run python .\04_python_engineering\27_mocking.py


Expected output:
{'city': 'Mumbai', 'temperature': 32, 'condition': 'Sunny'}
1
call('Mumbai')


4. Understand the three important concepts
Code	Meaning
Mock()	Creates a mock object
.return_value	Defines what the mocked function returns
.call_count	Counts how many times it was called
.call_args	Shows the arguments from the most recent call

Notice that no real weather API was contacted.
5. Experiment
Add another call:

result2 = api.get_weather("Pune")

print(result2)
print(api.get_weather.call_count)

Even though you passed "Pune", the mock returns the same predefined Mumbai response. That's because we haven't programmed it to behave differently based on the input.
Knowledge check
What does this statement do?
api.get_weather.return_value = {"temperature": 32}



A. Calls the actual weather API.

B. Defines the fake response returned whenever the mocked function is called.

C. Counts how many times the API was called.

D. Creates a real API connection.

Run the project and answer. We'll then learn side_effect, 
which lets mocks return different results or raise exceptions depending on the input.
"""

"""
Learning mocking alone is not sufficient. You should also learn how to make real API calls, handle real responses, deal with failures and then test the same code using mocks.

We'll follow both approaches throughout Project 27.
Our Project 27 learning plan
1. Mock basics — Completed
   
   Mock(), return_value, call_count, call_args.
2. Real API integration
   
   Use httpx and a working public API. Retrieve actual weather data, parse JSON and handle HTTP errors.
3. Mocking the real API function
   
   Write tests without making actual internet requests.
4. side_effect
   
   Return different responses, simulate exceptions and test failure scenarios.
5. patch()
   
   Replace actual API calls with mocks during testing.
6. Mocking LLM API calls
   
   Simulate successful LLM responses, API failures, timeouts and rate limits.
Next lesson: Real API integration
We'll use your suggested API, wttr.in.

One small correction to your URL: use a slash before the city.


import httpx

city = "Mumbai"

response = httpx.get(
    f"https://wttr.in/{city}?format=j1",
    timeout=15
)

response.raise_for_status()

data = response.json()

current = data["current_condition"][0]

print(f"Temperature in {city}: {current['temp_C']}°C")

You should get the actual current temperature returned by the service.
Create this file
04_python_engineering/27_real_api.py

"""