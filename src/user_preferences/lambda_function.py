import json
import user_helper_function

def lambda_handler(event, context):
    try:
        # Get the HTTP method (works for both HTTP API and REST API)
        method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod")

        if method == "GET":
            users =  user_helper_function.get_all_user_helper()

            return {
                    "statusCode": 200,
                    "headers": {
                            "Content-Type": "application/json"
                            },
                        "body": json.dumps({
                            "message": "success",
                            "data": users
                        }, default=float
                        )
                        }


        elif method == "POST":
            user = json.loads(event["body"])

            created_user = user_helper_function.create_users_helper(user)

            return {
                "statusCode": 201,
                "headers": {
                    "Content-Type": "application/json"
                },
                "body": json.dumps({
                    "message": "User successfully created",
                    "data": created_user
                })
            }


        else:

            return {
                "statusCode": 405,
                "body": json.dumps({
                    "message": "Method not allowed",
                    "data": []
                })
            }

    except Exception as err:

        print(str(err))

        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": str(err),
                "data": []
            })
        }
