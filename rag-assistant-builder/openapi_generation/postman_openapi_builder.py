import os
import requests
import uuid
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("POSTMAN_API_KEY")

POSTMAN_API_URL = "https://api.getpostman.com"


def generate_openapi_from_curl(curl_command: str):
    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/x-www-form-urlencoded"
    }

    import_url = f"{POSTMAN_API_URL}/imports"
    unique_name = f"agent-temp-{uuid.uuid4()}"

    import_body = {
        "input": curl_command,
        "inputFormat": "curl",
        "name": unique_name,
        "type": "collection"
    }

    # ✅ Send as form data
    response = requests.post(import_url, headers=headers, data=import_body)
    if response.status_code != 200:
        raise RuntimeError(f"Failed to import cURL: {response.text}")

    collection_uid = response.json()["collection"]["uid"]

    export_url = f"{POSTMAN_API_URL}/collections/{collection_uid}/export?exportType=OpenAPI&exportVersion=3.0"
    export_response = requests.get(export_url, headers=headers)
    if export_response.status_code != 200:
        raise RuntimeError(f"Failed to export OpenAPI: {export_response.text}")

    return export_response.json()
