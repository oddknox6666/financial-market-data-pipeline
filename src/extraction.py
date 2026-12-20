import os
from dotenv import load_dotenv
import requests
from typing import Any 
from requests.exceptions import HTTPError
import time
import math
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import random
from dateutil import parser


def load_api_key() -> str:

    load_dotenv() # load env variables from the .env file

    api_key = os.getenv("MASSIVE_API_KEY")

    if not api_key:
        raise ValueError("API key not found in environment variable 'MASSIVE_API_KEY'.")
    
    return api_key

# returns the url that is part of the get request
def build_url(endpoint: str, **kwargs) -> str: 

    # build a base url for a single security that requires multiple path parameters or a 
    # url for multiple securities that requires a single path parameter

    base = "https://api.massive.com/"
    try: 
        if endpoint == "custom_bars":
            url = base + f"v2/aggs/ticker/{kwargs['ticker']}/range/{kwargs['multiplier']}/{kwargs['timespan']}/{kwargs['start_date']}/{kwargs['end_date']}"
        elif endpoint == "grouped_daily":
            url = base + f"v2/aggs/grouped/locale/us/market/stocks/{kwargs['date']}"
        else: 
            raise ValueError("Unsupported endpoint. Choose custom_bars or grouped_daily")
    except KeyError as e: 
        raise KeyError(f"KeyError: Missing required path parameter {e} for endpoint {endpoint}")

    return url

# returns the header for the get request
def build_headers(api_key: str) -> dict[str,str]:
    return {"Authorization" : f"Bearer {api_key}"}

# as of Nov.2026, these query parameters are adjusted (for stock splits) and sorted in ascending order
# a function call is keyWord="true", for example
def build_params(**kwargs: str) -> dict[str,str]: 
    return kwargs

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        self.timestamps = []
        self.max_requests = max_requests
        self.window_seconds = window_seconds

        if self.max_requests <= 0:  
            raise ValueError("Input max_requests as positive integer")
        if self.window_seconds <= 0:
            raise ValueError("Input a positive value for window_seconds")

    # forces the program to wait the appropriate period when the program has reached its 5 requests per minute limit
    def enforce_rate_limit(self):
        while True: 
            current_time = time.monotonic()

            # so long as there are values in the list and said values are expired, remove from list, once not true, we enter the if-else block
            while (len(self.timestamps) > 0 and (current_time - self.timestamps[0] >= self.window_seconds)):
                self.timestamps.pop(0)

            # so long as the list does not contain 5 requests
            if len(self.timestamps) < self.max_requests: 
                self.timestamps.append(current_time)
                return
            # if it does, compute the wait time needed until the next request can be made, then put the executing block to sleep               
            else: 
                oldest_timestamp = self.timestamps[0]
                wait_time = self.window_seconds - (current_time - oldest_timestamp) 
                time.sleep(wait_time)

# detect and parse a retry-after value that deviates from a numeric value in seconds
def parse_retry_after(header_value: str | None) -> float | None:

    if header_value is None or header_value.strip() == "":
        return None

    # try-except to catch value errors
    try: 
        seconds = float(header_value)
        # seconds can be non-negative and finite
        if seconds >= 0 and math.isfinite(seconds):
            return seconds
    except ValueError: 
        pass

    try: 
        # parse a valid http retry date as a datetime object
        retry_date = parsedate_to_datetime(header_value) # the returned wait time (the returned value) would be some date
        
        # we compute the current date as a datetime object
        current_time = datetime.now(timezone.utc)

        # retry seconds is the future retry date in seconds minus the current date in seconds
        seconds = (retry_date - current_time).total_seconds()

        # ensures non-negative values are passed to sleep in get request
        return max(0.0, seconds)

    except (ValueError, IndexError, TypeError):
        return None

# exponential backoff calculation
def exponential_backoff(iterator: int) -> float: 
        base_delay = 1
        # max_delay becomes very useful as i grows to larger and larger ints, even just i=7 produces a 128s delay
        max_delay = 30
        backoff = min(max_delay, base_delay * (2 ** iterator))
        retry_after = random.uniform(0, backoff)
        return retry_after

# successfully construct and send a GET request
def get_request(url: str, params: dict[str, str], headers: dict[str, str], limiter: RateLimiter, timeout: float = 10.0) -> requests.Response:
    max_attempts = 3
    # the GET request
    for i in range(max_attempts):
        # enforcing request budget
        limiter.enforce_rate_limit()
        try:
            # send get request
            requestObject = requests.get(url, params=params, headers=headers,timeout=timeout)
        except requests.exceptions.ConnectionError as c:
            if i != max_attempts-1: 
                time.sleep(exponential_backoff(i))
            else: 
                raise ConnectionError(f"Internet connection failed: {c}") from c
            continue 
        except requests.exceptions.Timeout as t:
            if i != max_attempts-1:
                time.sleep(exponential_backoff(i))
            else:
                raise TimeoutError(f"Request timed out: {t}") from t
            continue 
        
        # return response object if successful
        if requestObject.status_code == 200: 
            return requestObject   

        # stop retrying certain 4xx/5xx and if on final attempt, if not, pull the wait time with 'get' {retry-after:time}
        elif requestObject.status_code in (429, 500, 502, 503, 504):
            if i == max_attempts -1:
                return requestObject
            
            # retrieve and parse retry-after datetime header
            retry_after = parse_retry_after(requestObject.headers.get("Retry-After"))

            #reject excessively long wait times and raise a ValueError
            if retry_after is not None and retry_after > 120: 
                raise ValueError(f'Retry-after wait time exceeds 120 seconds. It is: {retry_after} seconds.')

            # if a numeric value, pause execution for that specified time, else, pause for custom fallback time
            if retry_after is None: 
                retry_after = exponential_backoff(i)

            # pause execution for specified time  
            time.sleep(retry_after)

        else: 
            return requestObject

#verify response and deserialize json
def verify_response(response: requests.Response) -> dict[str,Any]:

    # raise exception if response object returns a http 4xx/5xx status code
    response.raise_for_status()

    try: 
        data = response.json()

    except requests.exceptions.JSONDecodeError as err:
        raise ValueError(f"Cannot deserialize API response: invalid JSON") from err

    if isinstance(data, dict):
        return data
    else:
        raise ValueError(f"Expected a JSON dictionary, received {type(data).__name__}")
    
## INPUT VALIDATION HELPERS

def validate_ticker(ticker_symbol: str) -> str:
    if type(ticker_symbol) is not str: 
        raise TypeError("Ticker symbol must be a string")
    # whitespace in ticker
    ws_in_ticker = any(t.isspace() for t in ticker_symbol)
    if not ticker_symbol or ws_in_ticker:
        raise ValueError("Ticker symbol can't be empty or contain any spaces")
    return ticker_symbol

def validate_positive_int(value: int) -> int:
    if type(value) is not int:
        raise TypeError("Value must be an integer")
    if value <= 0: 
        raise ValueError("Value must be greater than zero")
    return value

def validate_date(date: str) -> datetime: 
    if type(date) is not str: 
        raise TypeError("Date must be input as a string")
    
    try: 
        parsed_date = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Date must be a valid calendar date in YYYY-MM-DD format")
    if date != parsed_date.strftime("%Y-%m-%d"): 
        raise ValueError("Date must use zero-padded YYYY-MM-DD format")
    
    return parsed_date

def validate_daterange(start_date: str, end_date: str) -> None:
    start = validate_date(start_date) 
    end = validate_date(end_date)
    if start > end: 
        raise ValueError("Start date input exceeds end date input")

def validate_timespan(timespan: str) -> str:
    valid_timespans = ["second", "minute", "hour", "day", "week", "month", "quarter", "year"]
    if type(timespan) is not str:
        raise TypeError("Timespan must be a string")
    if timespan not in valid_timespans:
        raise ValueError("Timespan must be second, minute, hour, day, week, month, quarter, year")
    return timespan

def validate_sort(sort_val: str) -> str:  
    if type(sort_val) is not str:
        raise TypeError("Sort value must be a string")
    if sort_val not in ("asc", "desc"):
        raise ValueError("Sort value must be asc or desc")
    
    return sort_val

def validate_bool(bool_val: bool) -> bool:
    if type(bool_val) is not bool: 
        raise TypeError("Bool value must be True of False")
    return bool_val


# using the above helpers we: load the API key, build a complete get request, and return a valid response dictionary
def fetch_market_bars(ticker: str, multiplier: int, timespan: str, start_date: str, end_date: str, limiter: RateLimiter, adjusted: bool = True, sort: str = "asc") -> dict[str, Any]:
    
    # valid timespans, multipliers, and date format checks
    ticker = validate_ticker(ticker)
    multiplier = validate_positive_int(multiplier)
    timespan = validate_timespan(timespan)
    validate_daterange(start_date, end_date)
    sort = validate_sort(sort)
    adjusted = validate_bool(adjusted)
    
    api_key = load_api_key()
    url = build_url("custom_bars", ticker=ticker, multiplier=multiplier,timespan=timespan,start_date=start_date,end_date=end_date)
    header = build_headers(api_key)
    params = build_params(adjusted=str(adjusted).lower(), sort=sort)
    response = get_request(url, params, header, limiter, 10.0)
    data = verify_response(response)

    return data

def fetch_grouped_daily(date: str, limiter: RateLimiter, adjusted: bool = True, include_otc: bool = False) -> dict[str, Any]:
    
    validate_date(date)
    adjusted = validate_bool(adjusted)
    include_otc = validate_bool(include_otc)

    api_key = load_api_key()
    url = build_url("grouped_daily", date=date)
    header = build_headers(api_key)
    params = build_params(adjusted=str(adjusted).lower(), include_otc=str(include_otc).lower())
    response = get_request(url, params, header, limiter, 10.0)
    data = verify_response(response)

    return data

# started this module on 20NOV

