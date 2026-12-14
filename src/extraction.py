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


# successfully construct and send a GET request
def get_request(url: str, params: dict[str, str], headers: dict[str, str], limiter: RateLimiter, timeout: float = 10.0) -> requests.Response:
    max_attempts = 3
    # the GET request
    try:
        for i in range(max_attempts):
            # enforcing our request budget
            limiter.enforce_rate_limit()

            # send get request
            requestObject = requests.get(url, params=params, headers=headers,timeout=timeout)

            # return response object if successful
            if requestObject.status_code == 200: 
                return requestObject   

            # stop retrying certain 4xx/5xx and if on final attempt, if not, pull the wait time with 'get' {retry-after:time}
            elif requestObject.status_code in (429, 500, 502, 503, 504):
                if i == max_attempts -1:
                    return requestObject
                
                # retrieve and parse retry-after datetime header
                retry_after = parse_retry_after(requestObject.headers.get("Retry-After"))

                # if a numeric value, pause execution for that specified time, else, pause for my custom fallback time
                if retry_after is not None: 
                    retry_after = retry_after
                
                else: 
                    # comment goes here
                    base_delay = 1
                    # max_delay becomes very useful as i grows to larger and larger ints, even just 7 produces a 128s delay
                    max_delay = 30
                    backoff = min(max_delay, base_delay * (2 ** i))
                    retry_after = random.uniform(0, backoff)

                #pause execution for specified time   
                time.sleep(retry_after)

            else: 
                return requestObject

    except requests.exceptions.ConnectionError as c:
        raise ConnectionError(f"Internet connection failed: {c}") from c
    except requests.exceptions.Timeout as t:
        raise TimeoutError(f"Request timed out: {t}") from t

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






















# started this module on 20NOV

