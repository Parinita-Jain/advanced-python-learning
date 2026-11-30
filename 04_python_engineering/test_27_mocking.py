"""
Here is your mocking script converted into a proper pytest file.

Step 1: Rename your file

Rename 27_test_mocking.py to test_27_mocking.py so pytest automatically discovers it.

Step 2: Replace the contents of test_27_mocking.py

Notice how the try...except blocks and print() statements are replaced with assert and pytest.raises(...), 
and each scenario is separated into its own def test_...() function:
"""

import pytest
import httpx
from unittest.mock import Mock, patch
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

# Load the actual API module
api_path = Path(__file__).with_name("27_real_api.py")
spec = spec_from_file_location("weather_api", api_path)
api = module_from_spec(spec)
spec.loader.exec_module(api)


def fake_weather_response(url, timeout):
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None

    if "Mumbai" in url:
        fake_response.json.return_value = {"current_condition": [{"temp_C": "32"}]}
    elif "London" in url:
        fake_response.json.return_value = {"current_condition": [{"temp_C": "12"}]}
    else:
        raise ConnectionError("Weather service unavailable")

    return fake_response


# 1. Test successful responses
def test_get_weather_success():
    with patch("httpx.get", side_effect=fake_weather_response) as mock_get:
        mumbai_data = api.get_weather("Mumbai")
        london_data = api.get_weather("London")

        assert mumbai_data["current_condition"][0]["temp_C"] == "32"
        assert london_data["current_condition"][0]["temp_C"] == "12"
        assert mock_get.call_count == 2


# 2. Test connection error (e.g., network down)
def test_get_weather_connection_error():
    with patch("httpx.get", side_effect=fake_weather_response):
        with pytest.raises(ConnectionError, match="Weather service unavailable"):
            api.get_weather("Delhi")


# 3. Test HTTP 500 server error
def test_get_weather_http_500():
    fake_response = Mock()
    fake_response.status_code = 500
    fake_response.raise_for_status.side_effect = httpx.HTTPStatusError(
        "Internal Server Error",
        request=Mock(),
        response=fake_response,
    )

    with patch("httpx.get", return_value=fake_response):
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            api.get_weather("Mumbai")

        assert exc_info.value.response.status_code == 500


# 4. Test API timeout
def test_get_weather_timeout():
    with patch("httpx.get", side_effect=httpx.TimeoutException("API request timed out")):
        with pytest.raises(httpx.TimeoutException, match="API request timed out"):
            api.get_weather("Mumbai")


r"""
python -m pytest -v -s .\04_python_engineering\test_27_mocking.py

pytest will automatically find and run all 4 mocked unit tests in test_27_mocking.py and your live integration test in test_27_real_api.py in one go!

What changed and why?

• with pytest.raises(...): Replaces try...except. In pytest, a test passes if the expected error happens inside that block, and fails if no error occurs.
• exc_info.value: Lets you inspect the caught error object afterward (such as checking that status_code == 500).
• Separate test_ functions: If the HTTP 500 test fails, pytest still runs the timeout test and reports each pass/fail individually.

"""

