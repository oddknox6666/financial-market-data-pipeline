
import time
from unittest.mock import Mock, patch
from src.extraction import RateLimiter, get_request

limiter = RateLimiter(max_requests=2, window_seconds=1)

fake_response = Mock()
fake_response.status_code = 200

with patch("src.extraction.requests.get", return_value=fake_response) as mock_get:
    start = time.monotonic()

    for i in range(3):
        response = get_request(
            url="https://example.com",
            params={},
            headers={},
            limiter=limiter
        )

        print(f"Request {i + 1}: {time.monotonic() - start:.2f}s")

    print(f"HTTP calls attempted: {mock_get.call_count}")
