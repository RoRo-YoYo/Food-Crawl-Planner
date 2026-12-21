import requests
import json
import os
from configparser import ConfigParser
import  statistics
from datetime import date, datetime, timedelta, timezone, time
import boto3


dynamodb = boto3.resource("dynamodb", region_name="us-east-2")
table = dynamodb.Table("userPreferences")
#restaurant_table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"]) Cause error as not my account
OPERATION1_BASE_URL = "https://v28sm3xwpa.execute-api.us-east-2.amazonaws.com/prod"

def geo_api_helper(city, country):
    '''
    Given city and country, get user's current location through METEO GEO API: Returns latitude and longtitude
        The user has sent us two parameters:
        1. country
        2. city

        The parameters are coming in the body of the request, in JSON format.
    '''    
    try:
        country = country.upper()

        geo_api = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&countryCode={country}"

        response = requests.get(geo_api, timeout=10)

        response.raise_for_status()

        data = response.json()

        if "results" not in data or not data["results"]:
            raise ValueError(f"No such city: {city}, {country}")

        latitude = data["results"][0]["latitude"]
        longitude = data["results"][0]["longitude"]

        return latitude, longitude

    
    except requests.exceptions.HTTPError as err:
        print(f"HTTP error occurred: {err} (Status code: {err.response.status_code})")
        raise
    except ValueError as err:
        print(f"Value error occurred: {err}")
        raise


def searchNearbyPlaces(latitude, longtitude, radius, maxCafe):
    '''
        Use Nearby Search to find suitable locations

        INFO:
        A Nearby Search (New) request takes one or more place types, and returns a list of matching places within the specified area
        The Place object contains detailed information about a single place, with the fields being what was speficied in the FieldMask.
        {
        "places": [
            {
            object (Place)
            }
        ]
        }
    '''
    try:
        # setup AWS based on config file
        config_file = 'API_KEY.ini'
        os.environ['AWS_SHARED_CREDENTIALS_FILE'] = config_file

        configur = ConfigParser()
        configur.read(config_file)
        
        # configure for google place api access
        google_place_API = configur.get('google', 'Maps_Platform_API_Key')
    
        # Endpoint for Places API (New) Nearby Search
        nearBy_Search = "https://places.googleapis.com/v1/places:searchNearby"

        fields = [
            "places.id",
            "places.displayName",
            "places.formattedAddress",
            "places.rating",
            "places.types",
            "places.primaryType",
            "places.location",
            "places.priceRange",
            "places.regularOpeningHours",
            "places.servesVegetarianFood",
            "places.outdoorSeating",
            "places.goodForGroups",
            "places.goodForChildren",
            "places.allowsDogs",
            "places.goodForWatchingSports",
            "places.liveMusic",
            "places.accessibilityOptions",
            "places.currentOpeningHours",
            "places.businessStatus",
            "places.generativeSummary",
            "places.reviewSummary"
        ]
        
        # Required headers: API key and the specific fields
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": google_place_API,
            "X-Goog-FieldMask": ",".join(fields)
        }

        body = {
            # Required
            "locationRestriction" :  { 
                "circle": {
                    "center": {
                        "latitude": latitude,
                        "longitude": longtitude
                        },
                    "radius": radius
                }
            },
            # Optional
            "maxResultCount": int(maxCafe),
            "rankPreference": "DISTANCE", # Sort it by distance, so that the max results will shows place close to users

            "includedTypes": ["coffee_roastery", "coffee_shop", "coffee_stand","restaurant","bakery","dessert_shop","ice_cream_shop","pub",
                                "bar",   
                                # Same as the cuisine option in UI
                                "american_restaurant",
                                "chinese_restaurant",
                                "filipino_restaurant",
                                "french_restaurant",
                                "indian_restaurant",
                                "italian_restaurant",
                                "japanese_restaurant",
                                "korean_restaurant",
                                "mexican_restaurant",
                                "thai_restaurant",
                                "vietnamese_restaurant",
                                "seafood_restaurant",
                                "pizza_restaurant",
                                "halal_restaurant",
                                "family_restaurant"
                                
                                
                                 ] # General restaurant planner; Include types that don't inherently have the word restaurant to expand search
        }

        # Call Google Places API
        response = requests.post(
            nearBy_Search,
            headers=headers,
            json=body,
            timeout=15
        )

        # Check for errors
        response.raise_for_status()

        # Convert response to Python dictionary
        data = response.json()

        # Retrieve list of restaurants
        restaurants = data.get("places", [])
        
        return restaurants

    except requests.exceptions.HTTPError as err:
        print(f"HTTP error occurred: {err}")
        print(f"Status code: {err.response.status_code}")
        print(f"API response: {err.response.text}")
        raise    
    except Exception as e:
        print("**Exception")
        print("**Message:", str(e))


def restaurant_data_helper(restaurant):
    '''
    Standardized the restaurant data
    '''
    return {
        "place_id": restaurant.get("id"),
        "name": restaurant.get("displayName", {}).get("text"),
        "address": restaurant.get("formattedAddress"),
        "latitude": restaurant.get("location", {}).get("latitude"),
        "longitude": restaurant.get("location", {}).get("longitude"),
        "types": restaurant.get("types", []),
        "rating": restaurant.get("rating"),
        "cuisine": restaurant.get("types"),
        "price_range":  price_range_helper(restaurant.get("priceRange")),
        "business_hours": business_hours_helper(restaurant.get("regularOpeningHours")),
        "business_status": restaurant.get("businessStatus"),
        "vegetarian": restaurant.get("servesVegetarianFood"),
        "atmosphere": {
            "outdoor_seating": restaurant.get("outdoorSeating"),
            "good_for_groups": restaurant.get("goodForGroups"),
            "good_for_children": restaurant.get("goodForChildren"),
            "live_music": restaurant.get("liveMusic"),
            "dog_friendly": restaurant.get("allowsDogs"),
            "watching_sports": restaurant.get("goodForWatchingSports")
        },
        "place_summary": restaurant.get("generativeSummary", {}).get("overview", {}).get("text"),
        "review_summary": restaurant.get("reviewSummary", {}).get("text", {}).get("text")
    }

def price_range_helper(price_range):
    '''
    Helper for restaurant_data_helper. Get the cost, ignoring nano and currency (for now) 
    '''
    if not price_range:
        return None

    start = price_range.get("startPrice")
    end = price_range.get("endPrice")

    if start is None or end is None:
        return None
 
    min_price = (float(start.get("units", 0)))

    max_price = (float(end.get("units", 0)))

    return {
        "min_price": min_price,
        "max_price": max_price
    }

def business_hours_helper(OpeningHours):
    '''
    Helper for restaurant_data_helper. Get the opening hour and closing for today
    '''
    Google_API_Days = {
                        0 : "Sunday",
                        1 : "Monday",
                        2 : "Tuesday",
                        3 : "Wednesday",
                        4 : "Thursday",
                        5 : "Friday",
                        6 : "Saturday"
                        }

    today = date.today()
    Day_of_Week = today.strftime("%A")
    #print(Day_of_Week)

    if not OpeningHours:
        return None

    # An empty (but not absent) value indicates a place that is never open, e.g. because it is closed temporarily for renovations
    if "periods" in OpeningHours and OpeningHours.get("periods") in ("", None, [], {}):
        return None

    periods = OpeningHours.get("periods",[])

    opening_hours = None
    closing_hours = None
    for period in periods:
        openHour = period.get("open")
        closeHour = period.get("close")

        if openHour is None or closeHour is None:
            return None

        startDay = openHour.get("day")
        endDay = closeHour.get("day")

        # Check if match today's day: For google, a day of the week, as an integer in the range 0-6. 0 is Sunday, 1 is Monday, etc.
        if Google_API_Days[startDay] == Day_of_Week: #and Google_API_Days[endDay] == Day_of_Week:
            startHour = openHour.get("hour")
            endHour = closeHour.get("hour") 
        
            if openHour is None or closeHour is None:
                return None
            
            startMinutes = openHour.get("minute")
            endMinutes = closeHour.get("minute")     

            if startMinutes is None or endMinutes is None:
                return None

            opening_hours = time(startHour, startMinutes).strftime("%H:%M")
            closing_hours = time(endHour,endMinutes).strftime("%H:%M")
            break
            
        else:
            continue    

    return {
        "opening_hours": opening_hours,
        "closing_hours": closing_hours
    }




def status_filter_helper(restaurants, time_start, time_end):
    '''
    Exclude restaurants that is currently not operational nor is outside of the the crawl's start time and end-time
    '''
    time_start_dt = datetime.strptime(time_start, "%H:%M").time() 
    time_end_dt = datetime.strptime(time_end, "%H:%M").time() 
    #current_time = datetime.now().time()

    available_restaurants = []

    for restaurant in restaurants:
        compatible = True

        # Check if operational
        if restaurant.get("business_status") == "OPERATIONAL":

            # Check time
            business_hours = restaurant.get("business_hours")
            if business_hours is None:
                compatible = False

            else:    
                opening_hours = business_hours.get("opening_hours")
                closing_hours = business_hours.get("closing_hours")

                if opening_hours is None or closing_hours is None:
                    continue

                # Fix format
                opening_hours = datetime.strptime(opening_hours, "%H:%M").time()
                closing_hours = datetime.strptime(closing_hours, "%H:%M").time()

                # Restaurant is open 24 hours 
                if opening_hours == time(0, 0) and closing_hours == time(0, 0):
                    compatible = True

                # Same-day crawl
                elif time_start_dt < time_end_dt:

                    # Same-day business hours
                    if opening_hours < closing_hours:
                        compatible = (
                            opening_hours < time_end_dt
                            and closing_hours > time_start_dt
                        )

                    # Overnight business hours
                    elif opening_hours > closing_hours:
                        compatible = (
                            opening_hours < time_end_dt
                            or closing_hours > time_start_dt
                        )

                # Overnight crawl
                elif time_start_dt > time_end_dt:

                    # Same-day business hours
                    if opening_hours < closing_hours:
                        compatible = (
                            closing_hours > time_start_dt
                            or opening_hours < time_end_dt
                        )

                    # Overnight business hours
                    elif opening_hours > closing_hours:
                        compatible = True

        else:
            compatible = False

        if compatible:
            available_restaurants.append(restaurant)
        
    return available_restaurants

def dietary_filter_helper(restaurants, users):
    '''
    Exclude restaurants that cannot be confirmed to meet mandatory dietary restrictions.
    '''
    restrictions = set() # Unique sets

    for user in users:
        restrictions.update(user.get("dietary_restrictions", []))

    available_restaurants = []

    for restaurant in restaurants:

        compatible = True

        for restriction in restrictions:

            if restriction == "vegetarian":
                if restaurant.get("vegetarian") is not True:
                    compatible = False
                    break

            else:
                # Unsupported dietary restriction
                compatible = False
                break

        if compatible:
            available_restaurants.append(restaurant)

    return available_restaurants


def budget_score_helper(user_budget, restaurant_price):

    if restaurant_price is None: # Unknown
        return 0.5

    max_budget = float(user_budget["max"])

    min_price = restaurant_price["min_price"]
    max_price = restaurant_price["max_price"]

    # Fully affordable
    if max_price <= max_budget:
        return 1.0

    # Outside budget
    if min_price >= max_budget:
        return 0.0

    # Partially affordable
    return (max_budget - min_price) / (max_price - min_price)

def cuisine_score_helper(user,restaurant):
    '''
    Determine how well a restaurant's cuisine matches one user's cuisine preferences
    '''
    preferred = set(user.get("preferred_cuisines", []))
    disliked = set(user.get("disliked_cuisines", []))
    restaurant_types = set(restaurant.get("types", []))

    # Dislike takes precedence
    if disliked.intersection(restaurant_types):
        return 0.0

    # If preferred or no preference, then user is compatible to restuarant
    if preferred.intersection(restaurant_types) or not preferred:
        return 1.0

    return 0.5 # Neutral

def atmosphere_score_helper(user, restaurant):
    '''
    Score restaurant based on user's preferred atmosphere
    '''
    preferred = user.get("atmosphere", [])
    restaurant_atmosphere_google = restaurant.get("atmosphere", {})
    restaurant_atmosphere_bedrock = restaurant.get("AI_tags", {})

    if restaurant_atmosphere_bedrock:
        good_for_list = restaurant_atmosphere_bedrock.get("good_for", [])
        noise_level = restaurant_atmosphere_bedrock.get("noise_level")
        confidence = restaurant_atmosphere_bedrock.get("confidence") # Will always have value as it default to "low" otherwise
    else:
        good_for_list = []
        noise_level = None
        confidence = "low"

    confidence_score_metric = {
                        "low": 0.50,
                        "medium": 0.75,
                        "high": 1.00
                    }
    
    confidence_score = confidence_score_metric[confidence] 

    # No preference
    if not preferred:
        return 1.0
    
    score = 0.0

    for preference in preferred:
        # Using Google API 
        value = restaurant_atmosphere_google.get(preference)
        if value is True: 
            score += 1.0
        elif value is False:
            score += 0.0  

        #
        # Using Bedrock Tags; Score account for confidence
        #
        elif preference in good_for_list and good_for_list: # if list is not empty and prefence in it
            score += confidence_score


        elif noise_level is not None and preference in ["noise: quiet", "noise: moderate","noise: lively"]: # if noise_level is valid and preference is about noise
            if noise_level in [1] and preference == "noise: quiet":
                score += confidence_score
                
            elif noise_level in [2,3] and preference == "noise: moderate":
                score += confidence_score

            elif noise_level in [4,5] and preference == "noise: lively":
                score += confidence_score
            else:
                score += 0.5 # Neutral

        else: # Unknown
            score += 0.5 # Neutral

    return score / len(preferred) # Normalized value

def Individual_Score(user, restaurant):
    '''
    Calculate how well each remaining restaurant matches each user's budget, cuisine, and atmosphere preferences
    '''
    weights_value = [0.5, 0.3, 0.2]
    user_priority = user["priority"]
    
    weights = dict(zip(user_priority, weights_value))

    # Calculate score per criteria
    budget_score = budget_score_helper(user["budget"], restaurant["price_range"])

    # Placeholder for now
    atmosphere_score = atmosphere_score_helper(user, restaurant)
    cuisine_score = cuisine_score_helper(user, restaurant)

    # Individual Score: wBudget + wCuisine + wAtpmoshere
    individual_score = (weights["budget"] * budget_score + weights["cuisine"] * cuisine_score+ weights["atmosphere"] * atmosphere_score)

    return individual_score    

def Group_Score(users, restaurant):
    '''
        Combine individual scores into a group satisfaction score. Select the highest-scoring combination of restaurants
        Favor restaurants that everyone reasonably likes rather than restaurants that one person loves but another strongly dislikes.
    '''
    individual_scores = []

    for user in users:
        score = Individual_Score(user, restaurant)

        individual_scores.append(score)

    # Average Satisfaction: How much would the group like the restaurant overall?
    average_satisfaction = statistics.mean(individual_scores)

    # Standard Deviation: How different are the individual satisfaction scores?
    standard_deviation = statistics.pstdev(individual_scores)

    # Fairness penalty
    penalty = 0.5

    group_score = (average_satisfaction- penalty * standard_deviation)

    return group_score

def get_user_list_helper(user_ids):
    '''
    Retrieve complete preferences for selected users.
    Returns a list of user dictionaries.
    '''

    users = []

    for user_id in user_ids:

        response = table.get_item(
            Key={"user_id": user_id}
        )

        if "Item" not in response:
            raise ValueError(f"User not found: {user_id}")

        users.append(response["Item"])

    return users


""" def restaurant_bedrock_helper(restaurant):
    '''
    Retrieve additional restaurant information generated by Operation 1
    '''
    response = restaurant_table.get_item(Key={"restaurant_id": restaurant["place_id"]}) # Get the item with the matching place_id
    stored_restaurant = response.get("Item")

    # If don't exist, then AI tag and quality_score is empty/None
    if stored_restaurant is None:
        restaurant["AI_tags"] = {}
        restaurant["dietary_options"] = []
        return restaurant

    # Check for tagged status: if tagged, then get tags
    if stored_restaurant.get("tag_status") == "tagged":
        restaurant["AI_tags"] = stored_restaurant.get("tags")
    else:
        restaurant["AI_tags"] = {} # Else, empty

    # Check of dietary option; Helps expand option beyond google API vegetarian  
    restaurant["dietary_options"] = stored_restaurant.get("dietary_options") # Already handle [] if dietary_options parameter is not given

    return restaurant 
"""

def restaurant_bedrock_helper(restaurant):
    '''
    Retrieve additional restaurant information generated by Operation 1
    '''
    restaurant_id = restaurant.get("place_id") # Get the place_id

    restaurant["AI_tags"] = {} # Initialize as empty

    if restaurant_id is None:
        return restaurant

    url = f"{OPERATION1_BASE_URL}/restaurants/{restaurant_id}" 

    try:
        response = requests.get(url) # Call 

        if response.status_code == 404:
            return restaurant # Request not found; Still, return with the AI_tags as {}
        
        response.raise_for_status() # Account for other error, otherwise

        data = response.json()

        # Put in tags, {} if no tags
        restaurant["AI_tags"] = data.get("tags", {}) 
        
    except requests.exceptions.HTTPError as err:
        print(f"Operation 1 API error: {err}")
        print(f"Status code: {err.response.status_code}")
        print(f"API response: {err.response.text}")

    except requests.exceptions.RequestException as err:
        print(f"Operation 1 API error: {err}")

    return restaurant
