
# Data Extraction Module Design

Version: 0.2
Status: Draft

## 1. Purpose

A data extraction module that takes configurable request parameters, retrieves historical financial market data with an authenticated REST API, and returns a deserialized Python dictionary

The module supports both an individual security extraction and bulk market data extraction while operating within the external API's request rate limitations

## 2. Scope

### 2.1 Inside Scope 
Retrieve API credentials	
Construct endpoint URLs	
Construct HTTP headers	
Configure query parameters	
Send HTTP requests	
Handle request timeouts	
Handle HTTP errors	
Handle rate limits	
Deserialize JSON responses	
- Support ticker-based historical data extraction
- Support date-based bulk market data extraction
- Enforce API request rate limits proactively
- Implement bounded retries for transient request failures
- Support multiple extraction endpoint types

### 2.2 Outside Scope
- Sector and industry classification
- Statistical correlation modeling
- Predictive selection of related securities
- Database availability checks
- Background request scheduling
- Market data normalization and standardization
- Database insertion
- Financial analysis and visualization

## 3. Module Inputs

### 3.1 Custom Bars Endpoint - Implemented

- Ticker symbol
- Multiplier
- Timespan
- Start date
- End date
- Adjusted
- Sort

### 3.2 Grouped Daily Endpoint - Implemented

- Trading date
- Adjusted
- Include OTC securities

### 3.3 Reference Ticker Endpoints - Planned

### 3.4 Shared Configuration

- API credential
- Request timeout
- Maximum retry attempts
- Maximum requests per time window
- Rate limit time window

## 4. Module Outputs

A Python dictionary containing the deserialized API response,
including OHLCV records, timestamps, ticker information and
response metadata.

The response structure varies depending on the requested
endpoint.

The extraction module preserves the original response
structure. Standardization occurs in the transformation
module.

Failed requests produce an explicit error rather than
returning invalid financial data.


## 5. Functional Requirements

- EXT-FR-01: The module shall retrieve an API credential from the environment.
- EXT-FR-02: The module shall dynamically construct an aggregate bars endpoint URL.
- EXT-FR-03: The module shall authenticate requests using an HTTP authorization header.
- EXT-FR-04: The module shall support configurable query parameters.
- EXT-FR-05: The module shall execute HTTP GET requests to the financial data provider.
- EXT-FR-06: The module shall inspect returned HTTP status codes.
- EXT-FR-07: The module shall deserialize successful JSON responses into Python dictionaries.
- EXT-FR-08: The module shall retry rate-limited requests.
- EXT-FR-09: The module shall report failed requests to the caller.
- EXT-FR-10: The module shall support ticker-based historical data extraction through the Custom Bars endpoint.
- EXT-FR-11: The module shall support bulk daily market data extraction through the Grouped Daily endpoint.
- EXT-FR-12: The module shall enforce configurable request limits.
- EXT-FR-13: The module shall enforce rate limiting across endpoints.
- EXT-FR-14: The module shall retry transient network and server failures.
- EXT-FR-15: The module shall distinguish empty successful responses from failures.
- EXT-FR-16: The module shall validate request parameters before initiating API authentication and HTTP requests.

## 6. Nonfunctional Requirements

- EXT-NFR-01: API credentials shall not be hardcoded or logged.
- EXT-NFR-02: HTTP requests shall have a default timeout.
- EXT-NFR-03: Core functions shall be independently testable.
- EXT-NFR-04: Function names, parameters and return values shall be documented.
- EXT-NFR-05: Functions shall not depend on mutable global request parameters.
- EXT-NFR-06: Shared request logic shall be reusable across supported endpoints.
- EXT-NFR-07: Rate limit settings shall be configurable without modifying core extraction logic.
- EXT-NFR-08: Failed requests shall be logged without exposing API credentials.
- EXT-NFR-09: Retry attempts shall be bounded to prevent indefinite execution.


## 7. Function Decomposition

# authentication 
- load api key() --> retrieve credentials

# request construction 
- build url() --> construct endpoint
- build headers() --> prep authentication
- build params() --> build dict. of additional inputs

# request execution 
- RateLimiter class --> enforces the rate limit of the API
- get request() --> send GET request

# retry handling
- parse retry after --> interprets the server's Retry-After information
- exponential backoff --> calculates the delay before another attempt

# response handing
- verify response() --> check and deserialize response

# input validation 
- validate ticker() --> validates no empty or whitespace allowed in ticker
- valdiate positive int --> validates the value is a pos. int, used in multiplier
- validate date --> validates the date adheres to API format
- validate daterange --> validates start <= end date
- validate timespan --> validates specified timespan adheres to the API's allowable spans of time
- validate sort --> validates the input is one of two allowable inputs
- validate bool --> validates bool, used in query parameters

# endpoint interfaces
- fetch market bars --> retrieves aggregated historical OHLC/volume data for a specified ticker over a specified range
- fetch grouped daily --> retrieves daily OHLC/volume/vwap for all U.S. stocks on a specified day

## 8. Control Flow and Pseudocode
- API key is loaded, a valid endpoint is configured, a get request is sent. If valid, and upon a successful HTTP receipt, the module returns the requested data. If the get request is invalid, an error is raised, halting execution. If the request is valid, but HTTP response is unsuccessful, an error is raised, halting execution.

1. Receive configurable request parameters.
2. Validate input types, formats, and allowable values.
3. Retrieve API credentials.
4. Construct the endpoint URL, authorization headers, and query parameters.
5. Submit the HTTP GET request through the shared rate limiter.
6. Inspect the HTTP response.
7. If unsuccessful, determine whether the error is retryable.
8. Apply the appropriate retry strategy when permitted.
9. Deserialize successful JSON responses.
10. Verify the response structure.
11. Return the resulting Python dictionary.

## 9. Testing Strategy

The extraction module is tested using pytest. Unit tests independently verify input validation helpers and supporting functions, while integration tests verify endpoint-level behavior, request construction, parameter propagation, HTTP error handling, and fail-fast execution. Mock objects are used to isolate external API dependencies and prevent unnecessary network requests.

## 10. Future Enhancements
- fill in after ticker repository is built

### 10.1 Security Master

Maintain a database of approximately 1,000 securities,
classified by ticker symbol, sector and industry.

### 10.2 Statistical Relationship Modeling

Calculate statistical relationships between industries
using historical daily returns and Pearson correlation
coefficients.

Support a configurable correlation threshold for identifying
related industries.

Initial experimental threshold: 0.45

### 10.3 Correlation-Based Data Prefetching

Given a requested ticker symbol:

1. Identify its associated industry
2. Identify statistically related industries
3. Retrieve ticker symbols belonging to those industries
4. Determine which financial records are missing locally
5. Select an efficient extraction strategy
6. Schedule additional requests within API rate limits

### 10.4 Efficient Request Planning

- Prioritize explicit user requests
- Assign lower priority to background prefetching
- Avoid redundant requests for locally available data
- Select between ticker-based and date-based extraction
- Support incremental data retrieval
- Minimize unnecessary network communication

### 10.5 Performance Evaluation

Measure the effectiveness of the data acquisition strategy
using:

- API requests consumed
- Financial records retrieved per request
- Extraction latency
- Local database coverage
- Cache hit rate
- Prefetch hit rate
