import os
import json
from ibm_watsonx_ai import APIClient, Credentials

def get_generation_models():
    try:
        path = "cached_models.json"


        # Step 2: Load from cache
        with open(path, "r") as f:
            models_dict = json.load(f)

        if not isinstance(models_dict, dict):
            print("[Cached Fallback] JSON is not a dictionary.")
            return []

        # Step 3: Format for UI
        model_names = [
            f"{name.replace('_', ' ').title()} | {model_id}"
            for name, model_id in models_dict.items()
        ]
        return sorted(model_names)

    except Exception as e:
        print(f"[Watsonx Model Loader] Error: {e}")
        return []
