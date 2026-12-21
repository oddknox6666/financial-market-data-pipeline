import requests
import pytest
from unittest.mock import patch, Mock
from src.extraction import fetch_grouped_daily, RateLimiter

#succesful HTTP response helper

def create_successful_response():
    response = Mock()
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "queryCount": 1,
        "resultsCount": 0,
        "results": []
    }
    return response


## invalid date test
@pytest.mark.parametrize("date, expected_exception, expected_message", [
    (True, TypeError, "Date must be input as a string"),
    (4, TypeError, "Date must be input as a string"),
    (1.5, TypeError, "Date must be input as a string"),
    (None, TypeError, "Date must be input as a string"),
    ("", ValueError, "Date must be a valid calendar date in YYYY-MM-DD format"),
    ("okay", ValueError, "Date must be a valid calendar date in YYYY-MM-DD format"),
    ("2026-12-3", ValueError, "Date must use zero-padded YYYY-MM-DD format"),
    ("2026-1-5", ValueError, "Date must use zero-padded YYYY-MM-DD format"),
    ("2026-12-33", ValueError, "Date must be a valid calendar date in YYYY-MM-DD format")
])

def test_invalid_date_grouped_daily(date, expected_exception, expected_message):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # construct a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(expected_exception, match=expected_message):
                fetch_grouped_daily(date, limiter, True, False)
            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

## ADJUSTED TESTING

## invalid adjusted values test

@pytest.mark.parametrize("adjusted_val", [4, "incendiary", None, "", "true"])
def test_invalid_adjusted_input(adjusted_val):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(TypeError, match="Bool value must be True of False"):
                fetch_grouped_daily( "2026-12-10", limiter, adjusted_val, False)

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

successful_response = create_successful_response()

# valid adjusted values
@pytest.mark.parametrize("adjusted_val", [True, False])

def test_valid_adjusted_input(adjusted_val):
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # mock api key retrieval and http requests to avoid external dependencies
    # then constructing a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:
            data = fetch_grouped_daily( "2026-12-10", limiter, adjusted_val, False)
            assert mock_get.call_args.kwargs["params"]["adjusted"] == str(adjusted_val).lower()
            assert isinstance(data, dict)
            mock_api_key.assert_called_once()
            mock_get.assert_called_once()


## OTC TESTING

## invalid otc testing

@pytest.mark.parametrize("otc_val", [4, "incendiary", None, "", "true"])
def test_invalid_otc_input(otc_val):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(TypeError, match="Bool value must be True of False"):
                fetch_grouped_daily( "2026-12-10", limiter, True, otc_val)

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

successful_response = create_successful_response()

# valid otc values
@pytest.mark.parametrize("otc_val", [True, False])

def test_valid_otc_input(otc_val):
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # mock api key retrieval and http requests to avoid external dependencies
    # then constructing a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:
            data = fetch_grouped_daily( "2026-12-10", limiter, True, otc_val)
            assert mock_get.call_args.kwargs["params"]["include_otc"] == str(otc_val).lower()
            assert isinstance(data, dict)
            mock_api_key.assert_called_once()
            mock_get.assert_called_once()


## HTTP RESPONSE TESTING

# successful http response and expected inputs

# then constructing a deserialized json response and assigning it to successful_response
def test_successful_grouped_daily():

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    successful_response = Mock()
    successful_response.status_code = 200
    successful_response.headers = {}
    successful_response.json.return_value = {
        "queryCount": 3,
        "resultsCount": 0,
        "results": []
    }

    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:

            data = fetch_grouped_daily("2026-12-14", limiter, True, False)

            assert isinstance(data, dict)
            assert data["resultsCount"] == 0

            mock_api_key.assert_called_once()
            mock_get.assert_called_once()

            assert mock_get.call_args.args[0] == "https://api.massive.com/v2/aggs/grouped/locale/us/market/stocks/2026-12-14"
            assert mock_get.call_args.kwargs["headers"]["Authorization"] == "Bearer test_api_key"
            assert mock_get.call_args.kwargs["params"] == {
                "adjusted": "true",
                "include_otc": "false"
            }

## unsuccessful http response 
def test_unsuccessful_grouped_daily():
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # create a Mock object with unsuccessful response
    unsuccessful_response = Mock()
    unsuccessful_response.status_code = 404
    unsuccessful_response.headers = {}
    
    unsuccessful_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Client Error: Not Found")

    # error propagates with no deserialization attempt
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=unsuccessful_response) as mock_get:

            with pytest.raises(requests.exceptions.HTTPError, match="404"):
                fetch_grouped_daily("2026-12-14", limiter, True, False)

            mock_api_key.assert_called_once()
            mock_get.assert_called_once()
            unsuccessful_response.json.assert_not_called()
