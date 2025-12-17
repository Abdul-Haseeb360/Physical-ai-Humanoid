import requests
import json

# Test the backend API with the same format as the frontend would send
def test_api_compatibility():
    print("Testing API compatibility between frontend and backend...")

    # Test the query endpoint with a sample request in the format the updated frontend will send
    sample_request = {
        "query": "What is humanoid robotics?",
        "context": json.dumps({
            "selectedText": "Humanoid robotics is an interdisciplinary field",
            "currentPageUrl": "http://localhost:3000/docs/intro",
            "currentPageTitle": "Introduction to Humanoid Robotics",
            "additionalContext": "User is studying robotics engineering"
        }),
        "user_id": "test-session-123",
        "metadata": {
            "currentPageUrl": "http://localhost:3000/docs/intro",
            "currentPageTitle": "Introduction to Humanoid Robotics",
            "selectedText": "Humanoid robotics is an interdisciplinary field"
        }
    }

    try:
        response = requests.post("http://localhost:8001/api/query", json=sample_request)
        print(f"Query endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("Query successful! Response structure:")
            print(f"- Answer: {result.get('answer', '')[:100]}...")  # First 100 chars
            print(f"- Sources: {len(result.get('sources', []))} source(s)")
            print(f"- Query ID: {result.get('query_id', 'N/A')}")
            print(f"- Confidence: {result.get('confidence', 'N/A')}")
            print(f"- Timestamp: {result.get('timestamp', 'N/A')}")

            # Test if the response can be mapped to frontend format
            frontend_format = {
                "answer": result.get("answer"),
                "sources": result.get("sources", []),
                "queryId": result.get("query_id") or f"query_{12345}",  # fallback
                "confidence": result.get("confidence"),
                "timestamp": result.get("timestamp")
            }
            print("\nMapped to frontend format successfully!")
            print(f"Frontend queryId: {frontend_format['queryId']}")
        else:
            print(f"Query failed with status: {response.status_code}")
            print(f"Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Could not connect to backend. Is it running on port 8001?")
    except Exception as e:
        print(f"Error during test: {e}")

if __name__ == "__main__":
    test_api_compatibility()