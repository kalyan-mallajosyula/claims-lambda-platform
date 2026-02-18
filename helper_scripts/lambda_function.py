import os


def lambda_handler(event, context):
    name = os.getenv("NAME") or os.getenv("name", "World")
    print(f"Hello from {name}")
    return {
        "statusCode": 200,
        "body": f"Hello from {name}",
    }
