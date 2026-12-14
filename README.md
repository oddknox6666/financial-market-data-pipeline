# financial-market-data-pipeline
An end-to-end market analysis pipeline for automated ingestion, validation, storage, and analysis using Python and PostgreSQL 

## Project Overview

This project aims to provide an up-to-date financial market overview using extract-transform-load (ETL) principles. The completed application will provide individual stock data, aggregate market data, and sector correlation analysis to help users understand sector performance and relationships between sectors. Users will interact with these tools through an interactive graphical user interface (GUI).

## Current Implementation

The extraction module currently manages API key authentication, dynamic API endpoint configuration, request rate limiting, HTTP error handling, and retry logic.

## Testing

Testing includes Python's mock-based unit testing, simulated HTTP failure responses, and verification of API request and retry behavior.

## Technologies
The current tech stack is: 

Python 
Requests 
python-dotenv 
unittest.mock 
Jupyter Notebook 
VS Code

## Development Roadmap

•	Complete development and testing of the extraction module
•	Develop the transformation module to clean, organize, and standardize retrieved market data
•	Develop the load module to store transformed data in a relational database
•	Develop analytical tools to evaluate stock performance and sector correlations
•	Develop an interactive GUI that allows users to access, visualize, and analyze financial market data

## Setup
The project requires Python, Requests, and python-dotenv. A Massive API key is required to retrieve market data

API credentials are stored locally in a .env file, which is excluded from version control to prevent exposure of sensitive information

This project is currently under active development
