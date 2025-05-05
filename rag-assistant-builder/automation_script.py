import os

from ibm_watsonx_ai import APIClient, Credentials
import json

# Watsonx credentials
credentials = Credentials(
    api_key=os.getenv("WATSONX_API_KEY"),  # replace with actual key
    url="https://us-south.ml.cloud.ibm.com"
)

client = APIClient(credentials)

# Get all available text generation models
models_dict = client.foundation_models.TextModels.show()

# Filter and map model names to model IDs
mapping = {}
for name, model_id in models_dict.items():
    if "instruct" in model_id or "chat" in model_id or "t5" in model_id or "ul2" in model_id or "mistral" in model_id:
        mapping[name] = model_id

# Optional: print as Python code block
print("MODEL_NAME_TO_ID = " + json.dumps(mapping, indent=4))
