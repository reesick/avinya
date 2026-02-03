#!/bin/bash
BASE_URL="http://localhost:8000"

echo "=== TESTING ALL PATHS ==="

# Get all paths from OpenAPI
PATHS=$(curl -s "$BASE_URL/openapi.json" | python -c "
import sys, json
data = json.load(sys.stdin)
for path in data['paths'].keys():
    print(path)
")

# Test each path
for path in $PATHS; do
    echo -e "\n--- Testing: $path ---"
    
    # Try GET first (most common)
    response=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL$path")
    
    if [ "$response" = "200" ] || [ "$response" = "404" ]; then
        echo "GET: Status $response"
    else
        echo "GET: Status $response (unexpected)"
    fi
done