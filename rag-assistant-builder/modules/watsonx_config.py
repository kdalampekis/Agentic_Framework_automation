import os
import requests

WATSONX_API_KEY = os.getenv("WATSONX_API_KEY")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID")
WATSONX_REGION = os.getenv("WATSONX_REGION", "us-south")

IAM_URL = "https://iam.cloud.ibm.com/identity/token"
DEPLOYMENTS_URL = f"https://{WATSONX_REGION}.ml.cloud.ibm.com/ml/v1/deployments"

def get_watsonx_token():
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = f"grant_type=urn:ibm:params:oauth:grant-type:apikey&apikey={WATSONX_API_KEY}"
    response = requests.post(IAM_URL, headers=headers, data=data)
    response.raise_for_status()
    return response.json()["access_token"]

def get_generation_models():
    token = get_watsonx_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    response = requests.get(DEPLOYMENTS_URL, headers=headers, params={"project_id": WATSONX_PROJECT_ID})
    response.raise_for_status()
    deployments = response.json().get("resources", [])
    # Filter for generation type models
    return [d["entity"]["name"] for d in deployments if "generation" in d["entity"]["asset"]["asset_type"]]