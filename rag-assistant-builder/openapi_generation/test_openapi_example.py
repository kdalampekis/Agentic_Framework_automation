from postman_openapi_builder import generate_openapi_from_curl
import json

curl = '''
curl -X POST https://postman-echo.com/post \
  -H "Content-Type: application/json" \
  -d '{"message": "hello"}'
'''

try:
    openapi_spec = generate_openapi_from_curl(curl)
    print("✅ OpenAPI Exported Successfully:")
    print(json.dumps(openapi_spec, indent=2))
except Exception as e:
    print(f"❌ Error: {e}")
