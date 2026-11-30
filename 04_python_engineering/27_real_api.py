"""
import httpx

city = "London"

response = httpx.get(
    f"https://wttr.in/{city}?format=j1",
    timeout=15
)

response.raise_for_status()

data = response.json()
print(data)
print("===================================================")
current = data["current_condition"][0]
print(current)
print("===================================================")
print(f"Temperature in {city}: {current['temp_C']}°C")
"""

"""
If httpx is already installed from our FastAPI testing lessons, no additional installation is needed.
What we'll learn from this example
- httpx.get() — makes a real HTTP GET request.
- timeout=15 — prevents waiting indefinitely.
- raise_for_status() — raises an exception for unsuccessful HTTP responses.
- response.json() — converts JSON into Python data.
- data["current_condition"][0] — accesses the current weather record.
Important: This API depends on an external service, so availability and response times aren't guaranteed.
Your first experiment
Once it works, change:
city = "Mumbai"



to:
city = "London"



Observe how the actual API response changes.

We'll then take this exact working API function and learn how to mock it, 
so you understand both real-world API integration and professional testing practices.

Next: Convert the real API into a reusable function
Before mocking an API call, we should separate the API logic into a function.

Update 04_python_engineering/27_real_api.py:
"""

import httpx


def get_weather(city: str) -> dict:
    response = httpx.get(
        f"https://wttr.in/{city}?format=j1",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def main():
    city = "Mumbai"

    data = get_weather(city)
    current = data["current_condition"][0]

    print(f"Temperature in {city}: {current['temp_C']}°C")


if __name__ == "__main__":
    main()

"""
Why did we structure it this way?
- get_weather() handles the external API call.
- main() handles the application logic and output.
- if __name__ == "__main__" prevents main() from running automatically 
when another Python file imports this module.

Next experiment
Create a second file:

04_python_engineering/27_test_real_api.py

Add:
"""