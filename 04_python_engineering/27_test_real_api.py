

from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load the real API module
api_path = Path(__file__).with_name("27_real_api.py")

spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)

# Call the imported function
data = api.get_weather("London")

print(data["current_condition"][0]["temp_C"])


"""
Important distinction
Situation	What to use
Import normal Python module	import module_name
Module filename starts with a digit	importlib.util or rename the file
Testing FastAPI endpoints	TestClient(app)
Calling a function from a dynamically loaded module	api.function_name()

Mocking an external API
We already have get_weather() making a real HTTP request. Now we'll test the same function without contacting the internet.

Create:

04_python_engineering/27_test_mocking.py
"""