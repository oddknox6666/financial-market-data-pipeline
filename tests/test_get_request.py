import requests
from unittest.mock import Mock, patch
from src.extraction import get_request, RateLimiter

## simulate an http 200 response
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}

limiter = RateLimiter(max_requests=2, window_seconds=60)

with patch("src.extraction.requests.get", side_effect=[requests.exceptions.ConnectionError("Simulated connection failure"), successful_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        assert response is successful_response
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert len(limiter.timestamps) == 2
        print("\nConnection recovery test passed\n")


 ## simulate an http 503 response

failed_response = Mock()
failed_response.status_code = 503
failed_response.headers = {}   

side_effect=[failed_response, failed_response, failed_response]
limiter = RateLimiter(max_requests=3, window_seconds=60)

with patch("src.extraction.requests.get", side_effect=[failed_response, failed_response, failed_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        assert response is failed_response
        assert mock_get.call_count == 3
        assert len(limiter.timestamps) == 3
        print("503 exhaustion test passed\n")

## timeout to http==200 test

successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}
limiter = RateLimiter(max_requests=2, window_seconds=60)

with patch("src.extraction.requests.get", side_effect=[requests.exceptions.Timeout("Simulated timeout failure"), successful_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        assert response is successful_response
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert len(limiter.timestamps) == 2
        print("Timeout Recovery test passed\n")

## connection-error exhaustion 

limiter = RateLimiter(max_requests=3, window_seconds=60)

with patch("src.extraction.requests.get", side_effect=[requests.exceptions.ConnectionError("Simulated connection failure"), requests.exceptions.ConnectionError("Simulated connection failure"), requests.exceptions.ConnectionError("Simulated connection failure")]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        try: 
            response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        except ConnectionError:
            assert mock_get.call_count == 3
            assert mock_sleep.call_count == 2
            assert len(limiter.timestamps) == 3
            print("ConnectionError exhaustion test passed\n")
        else: 
            raise AssertionError("Expected ConnectionError after three attempts")
        
## timeout error exhaustion
limiter = RateLimiter(max_requests=3, window_seconds=60)

with patch("src.extraction.requests.get", side_effect=[requests.exceptions.Timeout("Simulated timeout failure"), requests.exceptions.Timeout("Simulated timeout failure"), requests.exceptions.Timeout("Simulated timeout failure")]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        try: 
            response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        except TimeoutError:
            assert mock_get.call_count == 3
            assert mock_sleep.call_count == 2
            assert len(limiter.timestamps) == 3
            print("TimeoutError exhaustion test passed\n")
        else: 
            raise AssertionError("Expected TimeoutError after three attempts")

## retry-after to http 200 recovery

limiter = RateLimiter(max_requests=3, window_seconds=60)
failed_response = Mock()
failed_response.status_code = 429
failed_response.headers = {"Retry-After": "5"}

with patch("src.extraction.requests.get", side_effect=[failed_response, successful_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert mock_sleep.call_args.args[0] == 5.0
        assert response is successful_response
        print("Retry-after to HTTP 200 recovery test passed\n")

## retry-after to fallback recovery

limiter = RateLimiter(max_requests=3, window_seconds=60)
failed_response = Mock()
failed_response.status_code = 429
failed_response.headers = {"Retry-After": "invalid"}

with patch("src.extraction.requests.get", side_effect=[failed_response, successful_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1
        assert 0 <= mock_sleep.call_args.args[0] <= 1
        assert response is successful_response
        print("Retry-after to fallback test passed\n")

## retry-after fail due to wait time excess

limiter = RateLimiter(max_requests=3, window_seconds=60)
failed_response = Mock()
failed_response.status_code = 429
failed_response.headers = {"Retry-After": "86400"}

with patch("src.extraction.requests.get", side_effect=[failed_response]) as mock_get:
    with patch ("src.extraction.time.sleep") as mock_sleep:
        try: 
            response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter, timeout=10.0)
        except ValueError: 
            assert mock_get.call_count == 1
            assert mock_sleep.call_count == 0
            print("Retry-after wait time exceeded 120 seconds\n")
        else: 
            raise AssertionError("Failed test - long wait times permitted")