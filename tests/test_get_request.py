from unittest.mock import Mock, patch
from src.extraction import get_request, RateLimiter

# simulate an http 503 response
failed_response = Mock()
failed_response.status_code = 503
failed_response.headers = {}

# simulate an http 200 response
successful_response = Mock()
successful_response.status_code = 200
successful_response.headers = {}

limiter = RateLimiter(max_requests=2, window_seconds=60)

with patch(
    "src.extraction.requests.get",
    side_effect=[failed_response, successful_response]
) as mock_get:
    response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter)
    assert response is successful_response
    assert mock_get.call_count == 2
    assert len(limiter.timestamps) == 2

side_effect=[failed_response, failed_response, failed_response]
limiter = RateLimiter(max_requests=3, window_seconds=60)

with patch(
    "src.extraction.requests.get",
    side_effect=[failed_response, failed_response, failed_response]
) as mock_get:
    response = get_request(url="https://example.com", params={}, headers={}, limiter=limiter)
    assert response is failed_response
    assert mock_get.call_count == 3
    assert len(limiter.timestamps) == 3