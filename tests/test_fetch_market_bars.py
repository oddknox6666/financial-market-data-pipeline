import math
import pytest
import requests
from unittest.mock import patch, Mock
from src.extraction import fetch_market_bars, RateLimiter

## successful http response and expected inputs

# RateLimiter object that enforces the API request limit
limiter = RateLimiter(max_requests=3, window_seconds=60)

# create a Mock object with successful response
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}

# mock api key retrieval and http requests to avoid external dependencies
# then constructing a deserialized json response and assigning it to successful_response
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:
        mock_get.return_value = successful_response
        successful_response.json.return_value = {
                    "ticker": "AAPL",
                    "resultsCount": 0,
                    "results": []
                }

        # call to fetch_market_bars
        data = fetch_market_bars("AAPL", 1, "day", "2026-12-10", "2026-12-14", limiter, True, "asc")

        # verify that data is a dictionary
        assert isinstance(data,dict)
        assert mock_get.call_count == 1
        assert data["ticker"] == "AAPL"
        print("\nData type check:")
        print(f'Data type is a {type(data)}')
        print(f'Dictionary indexing successful: {data["ticker"]}\n')

        args = mock_get.call_args
        print(f'mock_gets last function call: {args}\n')

        # assert statements to determine if the values are correct
        assert mock_get.call_args.args[0] == "https://api.massive.com/v2/aggs/ticker/AAPL/range/1/day/2026-12-10/2026-12-14"
        print("URL passed")
        assert mock_get.call_args.kwargs["headers"]["Authorization"] == "Bearer test_api_key"
        print("Header passed")
        assert mock_get.call_args.kwargs["params"] == {'adjusted': 'true', 'sort': 'asc'}
        print("Query parameters passed\n")


## successful response but query parameters are changed

# RateLimiter object that enforces the API request limit
limiter = RateLimiter(max_requests=3, window_seconds=60)

# create a Mock object with successful response
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}

# mock api key retrieval and http requests to avoid external dependencies
# then constructing a deserialized json response and assigning it to successful_response
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:
        mock_get.return_value = successful_response
        successful_response.json.return_value = {
                    "ticker": "AAPL",
                    "resultsCount": 0,
                    "results": []
                }

        # call to fetch_market_bars
        data = fetch_market_bars("AAPL", 1, "day", "2026-12-10", "2026-12-14", limiter, False, "desc")
        
        # verify that data is a dictionary
        assert isinstance(data,dict)
        print("\nData type check:")
        print(f'Data type is a {type(data)}')
        print(f'Dictionary indexing successful: {data["ticker"]}\n')

        args = mock_get.call_args
        print(f'mock_gets last function call: {args}\n')

        # assert statements to determine if the values are correct
        assert mock_get.call_args.args[0] == "https://api.massive.com/v2/aggs/ticker/AAPL/range/1/day/2026-12-10/2026-12-14"
        print("URL passed")
        assert mock_get.call_args.kwargs["headers"]["Authorization"] == "Bearer test_api_key"
        print("Header passed")
        assert mock_get.call_args.kwargs["params"] == {'adjusted': 'false', 'sort': 'desc'}
        print("Query parameters passed\n")       


## unsuccessful http response 

# RateLimiter object that enforces the API request limit
limiter = RateLimiter(max_requests=3, window_seconds=60)

# create a Mock object with unsuccessful response
unsuccessful_response = Mock()
unsuccessful_response.status_code = 404
unsuccessful_response.headers = {}

# mock api key retrieval 
# error propagates with no deserialization attempt
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:

        mock_get.return_value = unsuccessful_response
        
        unsuccessful_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Client Error: Not Found")

        #try/except block to catch 404 error
        try: 
            data = fetch_market_bars("AAPL", 1, "day", "2026-12-10", "2026-12-14", limiter, True, "asc")
        except requests.exceptions.HTTPError as err:
            assert "404" in str(err)
            print("HTTP 404 correctly raised an error")
        else: 
            raise AssertionError("Expected HTTPError, but none was raised")

        assert mock_get.call_count == 1
        unsuccessful_response.json.assert_not_called()
        print("No JSON deserialization attempted\n")

## date format validation test

# RateLimiter object that enforces the API request limit
limiter = RateLimiter(max_requests=3, window_seconds=60)

# create a Mock object with successful response
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}

# mock api key retrieval and http requests to avoid external dependencies
# then constructing a deserialized json response and assigning it to successful_response
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:
        mock_get.return_value = successful_response
        successful_response.json.return_value = {
                    "ticker": "AAPL",
                    "resultsCount": 0,
                    "results": []
                }
        try: 
            data = fetch_market_bars("AAPL", 1, "day", "2026-12-3", "2026-12-14", limiter, True, "asc")
        except ValueError as err: 
            mock_get.assert_not_called()
            assert "Date must use zero-padded YYYY-MM-DD format" in str(err)
            print("Date format test passed\n") 
        else:
            raise AssertionError("Expected ValueError for incorrectly formatted start date")

## date inputs out of order

# mock api key retrieval and http requests to avoid external dependencies
# then constructing a deserialized json response and assigning it to successful_response
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:
        mock_get.return_value = successful_response
        successful_response.json.return_value = {
                    "ticker": "AAPL",
                    "resultsCount": 0,
                    "results": []
                }
        try: 
            data = fetch_market_bars("AAPL", 1, "day", "2026-12-03", "2026-11-14", limiter, True, "asc")
        except ValueError as err: 
            mock_get.assert_not_called()
            assert "Start date input exceeds end date input" in str(err)
            print("Start date exceeds end date test passed\n") 
        else:
            raise AssertionError("Expected ValueError for start date exceeding end date")

## invalid multiplier

@pytest.mark.parametrize("multiplier, expected_exception, expected_message", [
    (-5, ValueError, "Value must be greater than zero"),
    (0, ValueError, "Value must be greater than zero"),
    (math.inf, TypeError, "Value must be an integer"),
    (math.nan, TypeError, "Value must be an integer"),
    ("     ", TypeError, "Value must be an integer"),
    (True, TypeError, "Value must be an integer"),
    (None, TypeError, "Value must be an integer"),
    (1.5, TypeError, "Value must be an integer")
])
def test_invalid_multiplier(multiplier, expected_exception, expected_message):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(expected_exception, match=expected_message):
                fetch_market_bars("AAPL", multiplier, "quarter", "2026-12-10", "2026-12-14", limiter, True, sort="asc")

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

## invalid timespan

# mock api key retrieval and http requests to avoid external dependencies
# then constructing a deserialized json response and assigning it to successful_response
with patch("src.extraction.load_api_key", return_value="test_api_key"):
    with patch("src.extraction.requests.get") as mock_get:
        mock_get.return_value = successful_response
        successful_response.json.return_value = {
                    "ticker": "AAPL",
                    "resultsCount": 0,
                    "results": []
                }
        try: 
            data = fetch_market_bars("AAPL", 1, "high", "2026-12-13", "2026-12-15", limiter, True, "asc")
        except ValueError as err: 
            mock_get.assert_not_called()
            assert "Timespan must be second, minute, hour, day, week, month, quarter, year" in str(err)
            print("Timespan test passed\n") 
        else:
            raise AssertionError("Expected ValueError for invalid timespan input")

## ticker symbol invalid input test

@pytest.mark.parametrize("ticker_symbol, expected_exception, expected_message", [
    (" MSFT", ValueError, "Ticker symbol can't be empty or contain any spaces"),
    ("MSFT ", ValueError, "Ticker symbol can't be empty or contain any spaces"),
    ("MS FT", ValueError, "Ticker symbol can't be empty or contain any spaces"),
    ("", ValueError, "Ticker symbol can't be empty or contain any spaces"),
    ("     ", ValueError, "Ticker symbol can't be empty or contain any spaces"),
    (4, TypeError, "Ticker symbol must be a string"),
    (True, TypeError, "Ticker symbol must be a string"),
    (None, TypeError, "Ticker symbol must be a string"),
    (1.5, TypeError, "Ticker symbol must be a string")
])
def test_invalid_ticker_input(ticker_symbol, expected_exception, expected_message):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(expected_exception, match=expected_message):
                fetch_market_bars(ticker_symbol, 1, "quarter", "2026-12-10", "2026-12-14", limiter, True, sort="asc")

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()


## ticker symbol valid input test
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}
successful_response.json.return_value = {
    "queryCount": 1,
    "resultsCount": 0,
    "results": []
}

@pytest.mark.parametrize("ticker_symbol", [
    "NVDA",
    "NVDA!",
    "!NVDA",
    "NV!DA",
    "!NV!!DA!"
])

def test_valid_ticker_input(ticker_symbol):
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # mock api key retrieval and http requests to avoid external dependencies
    # then constructing a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:
            data = fetch_market_bars(ticker_symbol, 3, "month", "2026-12-10","2026-12-14", limiter, True, sort="asc")
            assert isinstance(data, dict)
            assert ticker_symbol in mock_get.call_args.args[0]
            mock_api_key.assert_called_once()
            mock_get.assert_called_once()


## invalid sort values test

@pytest.mark.parametrize("sort_val, expected_exception, expected_message", [
    (4, TypeError, "Sort value must be a string"),
    ("incendiary", ValueError, "Sort value must be asc or desc"),
    ("", ValueError, "Sort value must be asc or desc"),
    ("ascending", ValueError, "Sort value must be asc or desc")
])
def test_invalid_sort_input(sort_val, expected_exception, expected_message):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:

            with pytest.raises(expected_exception, match=expected_message):
                fetch_market_bars("NVDA", 1, "day", "2026-12-10", "2026-12-14", limiter, True, sort=sort_val)

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

## valid sort value test- either asc or desc

successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}
successful_response.json.return_value = {
    "queryCount": 1,
    "resultsCount": 0,
    "results": []
}

@pytest.mark.parametrize("sort_val", ["asc", "desc"])

def test_valid_sort_input(sort_val):
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # mock api key retrieval and http requests to avoid external dependencies
    # then constructing a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:
            data = fetch_market_bars("AMD", 3, "month", "2026-12-10","2026-12-14", limiter, True, sort=sort_val)
            assert mock_get.call_args.kwargs["params"]["sort"] == sort_val
            assert isinstance(data, dict)
            mock_api_key.assert_called_once()
            mock_get.assert_called_once()

## invalid adjusted values test

@pytest.mark.parametrize("adjusted_val", [4, "incendiary", None, "", "true"])
def test_invalid_adjusted_input(adjusted_val):

    limiter = RateLimiter(max_requests=3, window_seconds=60)

    with patch("src.extraction.load_api_key") as mock_api_key:
        with patch("src.extraction.requests.get") as mock_get:
            with pytest.raises(TypeError, match="Bool value must be True of False"):
                fetch_market_bars("NVDA", 1, "day", "2026-12-10", "2026-12-14", limiter, adjusted=adjusted_val, sort="desc")

            mock_api_key.assert_not_called()
            mock_get.assert_not_called()

successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}
successful_response.json.return_value = {
    "queryCount": 1,
    "resultsCount": 0,
    "results": []
}

@pytest.mark.parametrize("adjusted_val", [True, False])

def test_valid_adjusted_input(adjusted_val):
    
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    # mock api key retrieval and http requests to avoid external dependencies
    # then constructing a deserialized json response and assigning it to successful_response
    with patch("src.extraction.load_api_key", return_value="test_api_key") as mock_api_key:
        with patch("src.extraction.requests.get", return_value=successful_response) as mock_get:
            data = fetch_market_bars("AMD", 3, "month", "2026-12-10","2026-12-14", limiter, adjusted=adjusted_val, sort="asc")
            assert mock_get.call_args.kwargs["params"]["adjusted"] == str(adjusted_val).lower()
            assert isinstance(data, dict)
            mock_api_key.assert_called_once()
            mock_get.assert_called_once()