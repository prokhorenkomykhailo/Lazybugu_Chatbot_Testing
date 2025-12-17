import requests
import time
import json

# Endpoint to test
API_URL = "https://lazybugu-chatbot-frontend-repo.vercel.app/api/chat/multi"

# Sample payload base (update headers if needed)
HEADERS = {
    "Content-Type": "application/json"
}

# Models to test (from your list)
MODELS = [
    "models/gemini-1.5-flash-latest",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-flash-002",
    "models/gemini-1.5-flash-8b",
    "models/gemini-1.5-flash-8b-001",
    "models/gemini-1.5-flash-8b-latest",
    "models/gemini-1.5-pro",
    "models/gemini-1.5-pro-002",
    "models/gemini-1.5-pro-latest",
    "models/gemini-2.0-flash",
    "models/gemini-2.0-flash-001",
    "models/gemini-2.0-flash-lite",
    "models/gemini-2.0-flash-lite-001",
    "models/gemini-2.5-flash",
    "models/gemini-2.5-flash-lite-preview-06-17",
    "models/gemini-2.5-pro",
    "models/gemini-2.5-pro-preview-06-05",
    "models/gemini-2.5-pro-preview-05-06",
    "models/gemini-2.5-flash-preview-05-20"
]

# Test prompt
TEST_QUERY = "Hi"

# Collect timing results
results = []

print("Benchmarking models...\n")

for model in MODELS:
    payload = {
        "query": TEST_QUERY,
        "model": model
    }

    try:
        start_time = time.time()
        response = requests.post(API_URL, headers=HEADERS, json=payload)
        elapsed = time.time() - start_time

        if response.status_code == 200:
            result = {
                "model": model,
                "status": "✅ OK",
                "response_time_sec": round(elapsed, 3)
            }
        else:
            result = {
                "model": model,
                "status": f"❌ {response.status_code}",
                "response_time_sec": round(elapsed, 3)
            }
    except Exception as e:
        result = {
            "model": model,
            "status": f"❌ ERROR ({str(e)})",
            "response_time_sec": None
        }

    print(f"{result['model']}: {result['status']} in {result['response_time_sec']}s")
    results.append(result)

# Sort and show top fastest models
print("\n--- Fastest Models ---")
fastest = sorted([r for r in results if r["response_time_sec"] is not None], key=lambda x: x["response_time_sec"])
for r in fastest[:5]:
    print(f"{r['model']} → {r['response_time_sec']}s")

# Optionally save results
with open("model_benchmark_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("\nBenchmarking complete. Results saved to 'model_benchmark_results.json'")
