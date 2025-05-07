from curl_utils import parse_and_validate_curl

curl_str = """curl -X POST https://api.sendgrid.com/v3/mail/send \
-H "Authorization: Bearer SG.fakekey" \
-H "Content-Type: application/json" \
-d '{"to":"user@example.com","subject":"Hi","content":"Hello!"}'"""

result = parse_and_validate_curl(curl_str)

if "error" in result:
    print("❌", result["error"])
else:
    print("✅ Extracted info:")
    print(json.dumps(result, indent=2))
