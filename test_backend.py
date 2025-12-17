import requests
import json

# Test the backend API endpoints
def test_backend():
    print("Testing backend API endpoints...")

    # Test health endpoint
    try:
        response = requests.get("http://localhost:8000/api/health")
        print(f"Health check status: {response.status_code}")
        if response.status_code == 200:
            print(f"Health response: {response.json()}")
        else:
            print(f"Health check failed with status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("Could not connect to backend. Is it running on port 8000?")

    # Test query endpoint with a sample request
    try:
        sample_query = {
            "query": "What is this system about?",
            "context": "Testing the RAG chatbot system",
            "user_id": "test_user"
        }
        response = requests.post("http://localhost:8000/api/query", json=sample_query)
        print(f"Query endpoint status: {response.status_code}")
        if response.status_code == 200:
            print(f"Query response: {response.json()}")
        else:
            print(f"Query failed with status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("Could not connect to query endpoint. Is backend running?")

if __name__ == "__main__":
    test_backend()