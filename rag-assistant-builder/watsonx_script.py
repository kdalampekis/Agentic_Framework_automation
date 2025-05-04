from ibm_watsonx_ai import APIClient, Credentials
import json

credentials = Credentials(
    url="https://us-south.ml.cloud.ibm.com",
    api_key="18xgwbDVdLiLC813QsTbrmO7GbUVP-3c5VNnzMTuSYji"
)

client = APIClient(credentials)
models_dict = client.foundation_models.TextModels.show()

# 🚨 Emergency debug print
print("\n🧠 Copy this into your cached_models.json:\n")
print(json.dumps(models_dict, indent=2))  # this prints the actual JSON text
