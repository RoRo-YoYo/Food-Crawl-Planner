import uuid
import boto3
from decimal import Decimal
dynamodb = boto3.resource('dynamodb', region_name='us-east-2')
table = dynamodb.Table('userPreferences')


def create_users_helper(user):
    '''
    Generate a unique user_id and insert a new user into DynamoDB. Returns the newly created user.
    '''
    user["user_id"] = str(uuid.uuid4())

    table.put_item(
        Item=user,
        ConditionExpression="attribute_not_exists(user_id)"
    )

    return user


def get_all_user_helper():
    '''
    Retrieve all user and preference from DynamoDB. Used for frontend dropdown and multiselect options. Returns a list of dictionaries.
    '''
    users = []

    #response = table.scan(
    #    ProjectionExpression="user_id, #n",
    #    ExpressionAttributeNames={"#n": "name"})

    response = table.scan()

    users.extend(response["Items"])

    while "LastEvaluatedKey" in response:
        response = table.scan(
            ProjectionExpression="user_id, #n",
            ExpressionAttributeNames={"#n": "name"},
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )

        users.extend(response["Items"])

    return users
    
