import json
import subprocess
from urllib.parse import urlparse
from collections import defaultdict


def parse_curl_with_cli(curl_command: str) -> dict:
    try:
        result = subprocess.run(
            ['curlconverter', '--language', 'json', curl_command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if result.returncode != 0:
            raise RuntimeError(f"curlconverter error: {result.stderr}")
        return json.loads(result.stdout)
    except Exception as e:
        raise RuntimeError(f"Failed to parse cURL: {e}")


def generate_openapi_spec(curl_commands):
    paths = defaultdict(dict)

    for curl in curl_commands:
        try:
            parsed = parse_curl_with_cli(curl)
            url = parsed.get("url", "")
            method = parsed.get("method", "get").lower()
            headers = parsed.get("headers", {})
            body = parsed.get("data") or parsed.get("body", None)
            query_params = parsed.get("queries", {})

            parsed_url = urlparse(url)
            path = parsed_url.path

            parameters = []

            # Query parameters
            for key, value in query_params.items():
                parameters.append({
                    "name": key,
                    "in": "query",
                    "required": False,
                    "schema": {"type": "string"},
                    "example": value
                })

            # Header parameters
            for key, value in headers.items():
                parameters.append({
                    "name": key,
                    "in": "header",
                    "required": False,
                    "schema": {"type": "string"},
                    "example": value
                })

            # Body content type detection
            content_type = headers.get("Content-Type", "application/json")
            request_body = {}
            if method in ["post", "put", "patch"] and body:
                request_body = {
                    "required": True,
                    "content": {
                        content_type: {
                            "example": body
                        }
                    }
                }

            # Construct the operation
            operation = {
                "summary": f"{method.upper()} {path}",
                "parameters": parameters,
                "responses": {
                    "200": {"description": "Success"}
                }
            }

            if request_body:
                operation["requestBody"] = request_body

            paths[path][method] = operation

        except Exception as e:
            print(f"❌ Error parsing cURL: {e}")

    return {
        "openapi": "3.0.0",
        "info": {
            "title": "Generated API",
            "version": "1.0.0"
        },
        "paths": dict(paths)
    }
