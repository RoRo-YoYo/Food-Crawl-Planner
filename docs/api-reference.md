# HTTP API Reference

The Food Crawl Planner uses RESTful APIs to support user preference management, personalized group recommendations, AI-powered restaurant tagging, and walking route optimization.

## User Preference and Group Recommendation Service

**Implementation: Rocelyn Young**

| Method | Endpoint | Description |
|---|---|---|
| POST | `/recommendation` | Generate personalized group restaurant recommendations. |
| POST | `/users` | Create a new user preference profile. |
| GET | `/users` | Retrieve registered user IDs and display names. |

### POST `/recommendation`

Evaluates restaurant candidates based on group constraints and individual preferences.

**Request Parameters**

| Parameter | Description |
|---|---|
| User preferences | Preferences of participating users |
| `city` | Target city |
| `country` | Target country |
| `radius` | Restaurant search radius |
| `time_start` | Food crawl start time |
| `time_end` | Food crawl end time |
| `stopNumber` | Requested number of restaurant stops |

**Response Codes**

| Status | Description |
|---|---|
| 200 OK | Returns a list of recommended restaurants. |
| 400 Bad Request | Missing required fields; returns an empty data list. |
| 500 Internal Server Error | Returns an error message and an empty data list. |

See [Group Recommendation Algorithm](recommendation-algorithm.md) for the scoring methodology.

### POST `/users`

Generates a unique user identifier and persists the user preference profile in DynamoDB.

**Request Parameters**

See the [User Preference Schema](database-schema.md#user-preference-table).

**Response Codes**

| Status | Description |
|---|---|
| 201 Created | Returns the newly created user. |
| 405 Method Not Allowed | Returns an empty data list. |
| 500 Internal Server Error | Returns an error message and an empty data list. |

### GET `/users`

Retrieves all registered user IDs and display names for participant selection.

**Request Parameters:** None.

**Response Codes**

| Status | Description |
|---|---|
| 200 OK | Returns a list of user dictionaries. |
| 405 Method Not Allowed | Returns an empty data list. |
| 500 Internal Server Error | Returns an error message and an empty data list. |

---

## Restaurant Tagging and Feedback Service

**Implementation: Team contribution**

These endpoints provide AI-generated restaurant tags and rating information used by the recommendation service.

| Method | Endpoint | Request Parameters |
|---|---|---|
| POST | `/restaurants` | `place_id`, `name`, `address`, `latitude`, `longitude`, `description`, `notes`, `hours` |
| POST | `/restaurants/{id}/feedback` | Restaurant ID, `rating` |
| GET | `/restaurants/{id}` | Restaurant ID |

### Response Codes

| Endpoint | Status | Description |
|---|---|---|
| POST `/restaurants` | 201 | Restaurant created, including tagging status and available tags and initial score. |
| | 400 | Invalid JSON or missing required fields. |
| | 404 | Unmatched route. |
| POST `/restaurants/{id}/feedback` | 200 | Updated restaurant record, including rating count and score when tagged. |
| | 400 | Invalid JSON or rating outside the range of 1–10. |
| | 404 | Restaurant not found or unmatched route. |
| GET `/restaurants/{id}` | 200 | Returns the restaurant record and stored tags. |
| | 404 | Restaurant not found. |

---

## Walking Route Optimization Service

**Implementation: Team contribution**

These endpoints generate and retrieve feasible walking routes using selected restaurant candidates.

| Method | Endpoint | Request Parameters |
|---|---|---|
| POST | `/route` | `start` (latitude, longitude), `num_stops` (1–8), `time_start`, `time_end`, optional `dwell_minutes`, `restaurants` (1–20) |
| GET | `/route/{route_id}` | Route ID |

### Response Codes

| Endpoint | Status | Description |
|---|---|---|
| POST `/route` | 200 | Returns ordered stops, arrival and departure times, excluded restaurants, route ID, and travel details. |
| | 400 | Invalid request. |
| | 404 | No feasible route. |
| | 500 | Server error. |
| GET `/route/{route_id}` | 200 | Returns saved route and request details. |
| | 400 | Invalid route ID. |
| | 404 | Route not found. |
| | 500 | Server error. |

## Source Code Scope

This public repository includes only my individual implementation of user preference management and group recommendation services. Other endpoints are documented to provide context for the overall system architecture and cross-service integration.
