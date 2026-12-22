# Database Schema

Food Crawl Planner uses Amazon DynamoDB for persistent user preference storage and restaurant metadata management.

## User Preference Table

**Implementation: Rocelyn Young**

The user preference table stores individual dining preferences and priority rankings used by the group recommendation algorithm.

### Key Design

| Property | Configuration |
|---|---|
| Table name | `userPreference` |
| Partition key | `user_id` |
| Partition key type | String |
| Identifier strategy | UUID |

### Attributes

| Attribute | DynamoDB Type | Description |
|---|---|---|
| `user_id` | String (S) | Unique user identifier and partition key. |
| `name` | String (S) | User display name. |
| `budget` | Map (M) | Minimum and maximum budget per stop. |
| `preferred_cuisines` | List (L) | Preferred Google Places type identifiers. |
| `disliked_cuisines` | List (L) | Disliked Google Places type identifiers. |
| `dietary_restrictions` | List (L) | Dietary restrictions; currently supports vegetarian requirements. |
| `atmosphere` | List (L) | Preferred amenities and AI-generated restaurant tags. |
| `priority` | List (L) | Ordered ranking of cuisine, budget, and atmosphere preferences. |

### Example User Record

The following is an illustrative record using synthetic user information.

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Example User",
  "budget": {
    "min": 10,
    "max": 25
  },
  "preferred_cuisines": [
    "korean_restaurant",
    "japanese_restaurant"
  ],
  "disliked_cuisines": [
    "fast_food_restaurant"
  ],
  "dietary_restrictions": [
    "vegetarian"
  ],
  "atmosphere": [
    "casual",
    "study_friendly"
  ],
  "priority": [
    "cuisine",
    "budget",
    "atmosphere"
  ]
}
```

### Database Access Patterns

| Operation | DynamoDB Method | Purpose |
|---|---|---|
| Create user | `put_item()` | Persist a newly generated user profile. |
| Retrieve individual user | `get_item()` | Retrieve preferences using the user ID. |
| List users | `scan()` | Retrieve registered users for participant selection. |
| Paginated retrieval | `LastEvaluatedKey` | Continue retrieving records across scan pages. |

### Design Rationale

- UUID-based partition keys support unique user identification.
- Nested maps represent related budget attributes within a single user record.
- Lists accommodate multiple cuisine, dietary, and atmosphere preferences.
- Ordered priority lists enable personalized scoring weights.
- DynamoDB integrates with AWS Lambda without requiring a dedicated database server.

---

## Tagged Restaurant Table

**Implementation: Team contribution**

Stores restaurant metadata, AI-generated tags, and aggregated user ratings. The recommendation service accesses restaurant tags through the restaurant service's REST API.

### Attributes

| Attribute | Type | Description |
|---|---|---|
| `restaurant_id` | String | Unique restaurant identifier. |
| `name` | String | Restaurant display name. |
| `address` | String | Human-readable address. |
| `lat` | Number | Restaurant latitude. |
| `lng` | Number | Restaurant longitude. |
| `hours` | String | Restaurant operating hours. |
| `dietary_options` | List | Available dietary options. |
| `tag_status` | String | Indicates whether AI tagging succeeded. |
| `rating_count` | Number | Number of accumulated ratings. |
| `rating_sum` | Number | Sum of accumulated ratings. |
| `tagged_at` | Number | Timestamp of restaurant tagging. |
| `tags` | Map | AI-generated restaurant classification tags. |
| `score` | Number | Average restaurant rating. |

### Restaurant Classification Tags

- `cheap_eats`
- `dates`
- `quick_bite`
- `solo`
- `celebration`
- `late_night`
- `brunch`
- `casual`
- `family`
- `study_friendly`

### Tagging Status

| Status | Description |
|---|---|
| `tagged` | Amazon Bedrock returned an output that was successfully parsed. |
| `untagged` | Tagging failed; no tags or initial score were added. |

## Cross-Service Integration

The group recommendation service retrieves user preferences directly from the user preference table and obtains restaurant tags through the independently deployed restaurant REST API.

This separates user preference management from restaurant tagging and allows each service to maintain responsibility for its own data.

## Source Code Scope

Only the user preference storage implementation is included in this public repository. The tagged restaurant schema is documented to illustrate the overall application architecture and service integration.
