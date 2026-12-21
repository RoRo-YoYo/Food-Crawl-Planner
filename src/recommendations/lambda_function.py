import requests
import json
import os
from configparser import ConfigParser
from operation3_helper_function import geo_api_helper, searchNearbyPlaces, restaurant_data_helper,dietary_filter_helper, status_filter_helper, Group_Score, get_user_list_helper,restaurant_bedrock_helper


def lambda_handler(event, context):
    '''
    Given group preference and individual preference, calculate each individual score then group score.
    Then, find the restuarant that best for the group

    The user has sent us two parameters:
    1.{user_list: {
                [
                "user_id": "user_001",
                    "name": "User A",
                    "budget": {
                        "min": 20,
                        "max": 50
                    },
                    "preferred_cuisines": ["cafe", "bakery"],
                    "disliked_cuisines": [],
                    "dietary_restrictions": ["vegetarian"],
                    "atmosphere": ["outdoor_seating"],
                    "priority": ["budget", "cuisine", "atmosphere"]
                
                ], 
                ...
            }
        }

    2. { Group_Preference : {
                            city: str,
                            country: str,
                            radius: int,
                            time_start: str "HH:MM",
                            time_end: str "HH:MM",
                            stopNumber: int
                                                }
        }

    The parameters are coming in the body of the request, in JSON format.
    '''
    try:
        print("**Calling Operation3: Group Recommendation Handler")

        print("**Accessing request body")
        
        if "body" not in event:
            raise Exception("request has no body")
        
        body = json.loads(event["body"]) # parse the json

        if "user_list" not in body:
            raise Exception("request has no key 'user_list'")
        if "Group_Preference" not in body:
            raise Exception("request has no key 'Group_Preference'")

        user_ids = body["user_list"]
        Group_Preference = body["Group_Preference"]

        print("**Retrieving user preferences from DynamoDB")
        user_list = get_user_list_helper(user_ids)

        print("user_list:", user_list)
        print("Group_Preference", Group_Preference)

        print("**Checking user values")
        for user in user_list:
            if "user_id" not in user:
                raise Exception("request has no user_id")
            if "name" not in user:
                raise Exception("request has no user name")
            if "budget" not in user:
                raise Exception("request has no user budget")
            if "preferred_cuisines" not in user:
                raise Exception("request has no preferred_cuisines")
            if "disliked_cuisines" not in user:
                raise Exception("request has no user disliked_cuisines")
            if "atmosphere" not in user:
                raise Exception("request has no user atmosphere")            
            if "priority" not in user:
                raise Exception("request has no user priority")            

                                                
        print("**Checking Group_Preference values")
        if "country" not in Group_Preference:
            raise Exception("request has no country")
        if "city" not in Group_Preference:
            raise Exception("request has no city")
        if "radius" not in Group_Preference:
            raise Exception("request has no radius")
        if "time_start" not in Group_Preference:
            raise Exception("request has no time_start")
        if "time_end" not in Group_Preference:
            raise Exception("request has no time_end")
        if "stopNumber" not in Group_Preference:
            raise Exception("request has no stopNumber")
                
        country = Group_Preference["country"].upper()
        city = Group_Preference["city"]
        radius = Group_Preference["radius"]
        time_start = Group_Preference["time_start"]
        time_end = Group_Preference["time_end"]
        stopNumber = Group_Preference["stopNumber"]

        print("country:", country)
        print("city:", city)
        print("radius:", radius)
        print("time_start:", time_start)
        print("time_end:", time_end)

        print("**Calling geo_api_helper")
        (lat, long) = geo_api_helper(city,country)

        print("**Calling searchNearbyPlaces")
        restaurants = searchNearbyPlaces(lat,long,radius,maxCafe=20)
        print("Restaurants found:", len(restaurants))

        print("**Calling restaurant_data_helper in loops")
        restaurant_list = []
        for restaurant in restaurants:
            data = restaurant_data_helper(restaurant)
            restaurant_list.append(data)
        print("Restaurants processed:", len(restaurant_list))

        print("**Calling status_filter_helper")
        available_restaurants = status_filter_helper(restaurant_list, time_start, time_end)
        print("After status filter:", len(available_restaurants))

        print("**Calling dietary_filter_helper")
        available_restaurants = dietary_filter_helper(available_restaurants, user_list)
        print("After dietary filter:", len(available_restaurants))

        print("**Calling restaurant_bedrock_helper in loops")
        available_restaurant_list_bedrock = []
        for restaurant in available_restaurants:
            data = restaurant_bedrock_helper(restaurant)
            available_restaurant_list_bedrock.append(data)
        print("Restaurants processed with Bedrock Info:", len(available_restaurant_list_bedrock))

        print("**Calling Group_Score**")
        for resto in available_restaurant_list_bedrock:
            resto["group_score"] = Group_Score(user_list, resto) # Add group score to dict


        ranked_restaurants = sorted( # Sort
            available_restaurant_list_bedrock,
            key=lambda r: r["group_score"],
            reverse=True
        )
        print("Ranked restaurants:", len(ranked_restaurants))

        top_ranked_restaurants = ranked_restaurants[:stopNumber]
        top_ranked_restaurants = ranked_restaurants[:stopNumber]

        body = {
        "message": "success",
        "data": top_ranked_restaurants
        }

        return {
            'statusCode': 200,
            'body': json.dumps(body)
        }
    
    except Exception as e:
        print("**Exception")
        print("**Message:", str(e))
    
        body = {
        "message": str(e),
        "data": []
        }

        if str(e).startswith("request has no"):
            # client error as we were not called correctly:
            return {
                'statusCode': 400,
                'body': json.dumps(body)
            }
        else:
            # server-side error:
            return {
                'statusCode': 500,
                'body': json.dumps(body)
            }


