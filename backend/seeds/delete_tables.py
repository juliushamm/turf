import boto3
import os
import time

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")

dynamodb = boto3.client("dynamodb", endpoint_url=DYNAMO_ENDPOINT)

def delete_all_tables():
    tables = dynamodb.list_tables().get("TableNames", [])
    if not tables:
        print("No tables to delete.")
        return

    for table_name in tables:
        print(f"Deleting table: {table_name}")
        dynamodb.delete_table(TableName=table_name)
        # Wait until the table is really deleted
        while table_name in dynamodb.list_tables().get("TableNames", []):
            time.sleep(1)
    print("All tables deleted.")

if __name__ == "__main__":
    delete_all_tables()
