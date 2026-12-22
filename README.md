# Food Crawl Planner | Serverless Cloud Application

A collaborative cloud-based application developed for Northwestern University's Scalable Software Architectures course, integrating AI-powered restaurant tagging, personalized group recommendations, and walking route optimization.

## Project Overview

Food Crawl Planner simplifies group dining decisions by generating personalized restaurant recommendations based on individual preferences and shared group constraints.

The application integrates three services:

- **Restaurant Tagging:** AI-powered restaurant classification and feedback processing.
- **Route Optimization:** Walking route planning based on geographic and scheduling constraints.
- **Group Recommendations:** Personalized restaurant selection using fairness-aware preference scoring.

## Individual Contributions

**Role:** Backend Developer  
**Responsibility:** Group Recommendation and User Preference Management  
**Development Period:** November – December 2026

- Designed and implemented a DynamoDB-backed user preference management system with UUID-based partition keys, structured preference attributes, and personalized priority rankings.
- Developed serverless REST APIs using AWS Lambda and API Gateway for persistent profile storage, paginated retrieval, and group recommendation processing.
- Engineered a group recommendation algorithm applying constraint-based filtering, weighted preference scoring, and a standard deviation-based fairness penalty.
- Integrated Google Places API, Open-Meteo Geocoding API, and externally generated AI restaurant tags through REST APIs.

## System Architecture

![System Architecture](docs/architecture.png)

## Technologies

**Individual Implementation:** Python, AWS Lambda, Amazon API Gateway, Amazon DynamoDB, Google Places API, Open-Meteo Geocoding API, REST APIs.

**Additional Team Technologies:** Amazon Bedrock, Amazon Location Service, Streamlit.

## Documentation and Demonstration

| Resource | Description |
|---|---|
| [Application Demo](Demo/) | Application screenshots and video demonstration |
| [HTTP API Reference](docs/api-reference.md) | Endpoints, request parameters, and response codes |
| [Database Schema](docs/database-schema.md) | DynamoDB data models and access patterns |
| [Recommendation Algorithm](docs/recommendation-algorithm.md) | Weighted preference scoring, fairness penalty, and ranking methodology |

## Source Code Availability

The complete application and original development history are maintained in a private team repository.

This public repository serves as a portfolio showcase containing technical documentation and sanitized versions of my individual backend contributions. Source code developed by other team members is not included.

## Acknowledgments

Developed collaboratively at Northwestern University. Restaurant tagging, walking route optimization, and frontend development were implemented by other team members.
