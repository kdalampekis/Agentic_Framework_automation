# curl_utils.py
import curlconverter
from urllib.parse import urlparse
import json

REQUIRED_HEADERS = ["Authorization", "Content-Type"]

def parse_and_validate_curl(curl_str: str):
    try:
        parsed = curlconverter.parse(curl_str)
    except Exception as e:
        return {"error": f"Failed to parse cURL: {e}"}

    method = parsed.get("method", "GET").upper()
    url = parsed.get("url", "")
    headers = parsed.get("headers", {})
    body = parsed.get("body", "")
    cookies = headers.get("Cookie", None)

    # Parse domain and path
    parsed_url = urlparse(url)
    domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
    path = parsed_url.path

    # Validate headers
    missing_headers = [h for h in REQUIRED_HEADERS if h not in headers]

    warnings = []
    if missing_headers:
        warnings.append(f"Missing headers: {', '.join(missing_headers)}")
    if not body and method in ["POST", "PUT", "PATCH"]:
        warnings.append("Body is empty for a modifying request.")
    if "Authorization" in headers and "Bearer" not in headers["Authorization"]:
        warnings.append("Authorization header does not look like a bearer token.")

    return {
        "method": method,
        "url": url,
        "domain": domain,
        "path": path,
        "headers": headers,
        "cookies": cookies,
        "body": body,
        "warnings": warnings
    }
