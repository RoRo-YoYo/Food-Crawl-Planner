# Group Recommendation Algorithm

## Overview

The group recommendation algorithm identifies restaurants that accommodate individual dining preferences while balancing overall group satisfaction.

The algorithm combines constraint-based filtering, personalized weighted scoring, and a standard deviation-based fairness penalty.

## 1. Recommendation Pipeline

1. Retrieve participating user profiles from DynamoDB.
2. Convert the requested city and country into geographic coordinates using Open-Meteo Geocoding API.
3. Retrieve nearby restaurants through Google Places API.
4. Filter restaurant candidates according to group constraints.
5. Retrieve available AI-generated restaurant tags through the restaurant service.
6. Calculate individual satisfaction scores.
7. Calculate fairness-adjusted group scores.
8. Rank candidates and return the requested number of restaurants.

## 2. Constraint-Based Filtering

Before calculating preference scores, restaurant candidates are evaluated against the following constraints:

| Constraint | Requirement |
|---|---|
| Geographic Location | Within the specified search radius |
| Operational Status | Restaurant must be operational |
| Business Hours | Operating hours must overlap the requested food crawl window |
| Dietary Restrictions | Must accommodate vegetarian requirements when specified |

Filtering reduces the candidate pool before personalized scoring is performed.

## 3. Individual Preference Scoring

Each restaurant is evaluated against three preference categories:

| Category | Evaluation Criteria |
|---|---|
| Budget | Compatibility with individual budget preferences |
| Cuisine | Alignment with preferred and disliked cuisine types |
| Atmosphere | Compatibility with preferred amenities and AI-generated restaurant tags |

### Dynamic Preference Weights

Each user specifies a priority ranking for the three preference categories. Weights are assigned according to their relative importance.

| Priority | Weight |
|---|---:|
| First | 0.5 |
| Second | 0.3 |
| Third | 0.2 |
| **Total** | **1.0** |

For example, two users may have different priorities:

| Category | User A | User B |
|---|---:|---:|
| Budget | 0.5 | 0.2 |
| Cuisine | 0.3 | 0.5 |
| Atmosphere | 0.2 | 0.3 |

This allows the same restaurant to receive different satisfaction scores depending on individual priorities.

### Individual Satisfaction Formula

```
S(i, r) = wb × B(i, r) + wc × C(i, r) + wa × A(i, r)
```

Where:

- `S(i, r)` — Individual satisfaction score for user i and restaurant r.
- `B(i, r)` — Budget compatibility score.
- `C(i, r)` — Cuisine compatibility score.
- `A(i, r)` — Atmosphere compatibility score.
- `wb` — User-specific budget weight.
- `wc` — User-specific cuisine weight.
- `wa` — User-specific atmosphere weight.

The weights satisfy:

```
wb + wc + wa = 1
```

## 4. Group Recommendation Scoring

Selecting restaurants based solely on average satisfaction may overlook substantial differences between individual preferences.

To address this limitation, the algorithm incorporates both average satisfaction and satisfaction disparity.

### Average Satisfaction

```
μ = Σ S(i, r) / n
```

Where:

- `μ` — Average satisfaction for restaurant r.
- `n` — Number of participating users.
- `Σ` — Summation across all participating users.
- `S(i, r)` — Individual satisfaction score.

This measures how well a restaurant satisfies the group overall.

### Satisfaction Disparity

```
σ = √(Σ (S(i, r) − μ)² / n)
```

Where:

- `σ` — Population standard deviation of individual satisfaction scores.
- `μ` — Average individual satisfaction.
- `n` — Number of participating users.

A higher standard deviation indicates greater disagreement among participants.

### Fairness-Adjusted Group Score

```
G(r) = μ − λσ
```

Where:

- `G(r)` — Final group recommendation score.
- `μ` — Average individual satisfaction.
- `σ` — Population standard deviation.
- `λ` — Fairness penalty coefficient.

The implemented fairness penalty coefficient is 0.5.

Therefore, the final scoring formula becomes:

```
G(r) = μ − 0.5σ
```

Higher average satisfaction increases the final score, while greater satisfaction disparity reduces it.

### Python Implementation

The group scoring methodology can be expressed as:

```python
import statistics

def Group_Score(users, restaurant):
    individual_scores = [
        Individual_Score(user, restaurant)
        for user in users
    ]

    average_satisfaction = statistics.mean(individual_scores)
    standard_deviation = statistics.pstdev(individual_scores)

    penalty = 0.5

    group_score = average_satisfaction - penalty * standard_deviation

    return group_score
```

## 6. Recommendation Selection

Restaurant candidates are sorted in descending order according to their fairness-adjusted group scores.

The highest-ranked candidates are selected according to the requested number of stops.

Walking route optimization is handled by a separate team service and is not part of the group scoring algorithm.

## 7. Computational Complexity

Let:

- `R` — Number of eligible restaurant candidates.
- `U` — Number of participating users.

| Operation | Time Complexity |
|---|---|
| Individual Preference Scoring | O(RU) |
| Group Satisfaction Calculation | O(RU) |
| Restaurant Ranking | O(R log R) |

Assuming constant-time preference category evaluation, the overall time complexity of the scoring and ranking stages is:

```
O(RU + R log R)
```

External API requests, database retrieval, and variable-length preference comparisons are excluded from this simplified complexity analysis.

## 8. Design Considerations and Limitations

### Personalization

Dynamic preference weights accommodate differences in individual priorities rather than applying identical scoring criteria to all participants.

### Fairness

The standard deviation-based penalty discourages recommendations with substantial satisfaction disparities.

### Configurability

The fairness coefficient can be adjusted to change the balance between average satisfaction and preference consistency.

| Coefficient | Behavior |
|---|---|
| λ = 0 | Considers average satisfaction only |
| λ = 0.5 | Balances average satisfaction and disparity |
| Higher λ | Places greater emphasis on consistent satisfaction |

### Data Availability

Recommendation quality depends on the availability and accuracy of restaurant metadata, operating hours, dietary information, and AI-generated tags.

### Heuristic Scoring

Preference weights and the fairness coefficient are manually selected rather than learned or optimized using historical user behavior.

### Independent Ranking

Restaurants are evaluated individually rather than as complete food crawl combinations. Consequently, the algorithm does not guarantee a globally optimal restaurant combination.

## Related Documentation

- [HTTP API Reference](api-reference.md)
- [Database Schema](database-schema.md)
- [Project Overview](../README.md)

