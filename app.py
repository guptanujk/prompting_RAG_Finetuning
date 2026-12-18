
import json
import time
import csv
import urllib.request
from jsonschema import validate, ValidationError

# 1. Ollama API endpoint
URL = "http://localhost:11434/api/generate"

# 2. Experiment configuration
MODEL = "llama3.2:3b"
TEMPERATURE = 1
TOTAL_RUNS = 5

# 3. Synthetic Kubernetes alert
alert_data = {
    "alert_name": "KubernetesPodCrashLoop",
    "severity": "warning",
    "cluster": "production-gke",
    "namespace": "payments",
    "pod": "payment-api-7d8f9c",
    "container": "payment-api",
    "pod_status": "CrashLoopBackOff",
    "restart_count": 12,
    "last_termination_reason": "OOMKilled",
    "cpu_usage_percent": 78,
    "memory_usage_percent": 96,
    "memory_limit": "512Mi",
    "alert_duration_minutes": 10
}

# 4. Required response structure
schema = {
    "type": "object",
    "properties": {
        "severity": {
            "type": "string",
            "enum": ["low", "medium", "high", "critical", "unknown"]
        },
        "observed_facts": {
            "type": "array",
            "items": {"type": "string"}
        },
        "possible_causes": {
            "type": "array",
            "items": {"type": "string"}
        },
        "missing_information": {
            "type": "array",
            "items": {"type": "string"}
        },
        "recommended_actions": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "severity",
        "observed_facts",
        "possible_causes",
        "missing_information",
        "recommended_actions"
    ],
    "additionalProperties": False
}

# 5. Fixed prompt
prompt = f"""
You are an experienced Site Reliability Engineer.

Analyse this Kubernetes alert:

{json.dumps(alert_data, indent=2)}

Follow these rules:

1. Read all fields in the alert carefully.
2. Include important supplied evidence in observed_facts.
3. Identify possible causes using the supplied evidence.
4. Pay particular attention to last_termination_reason,
   memory_usage_percent and memory_limit.
5. Do not report information as missing if it exists in the alert.
6. Do not invent metrics, logs or events.
7. Keep the alert severity separate from your assessment.
8. Recommend safe diagnostic actions before suggesting
   infrastructure changes.

Return the response using the required JSON structure.
"""

# 6. Store experiment results
results = []

# 7. Execute five runs
for run_number in range(1, TOTAL_RUNS + 1):

    print(f"\nStarting experiment run {run_number}/{TOTAL_RUNS}")

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "format": schema,
        "options": {
            "temperature": TEMPERATURE
        },
        "stream": False
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start_time = time.perf_counter()

    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read().decode("utf-8"))

    end_time = time.perf_counter()

    client_latency = end_time - start_time

    # 8. Parse and validate model output
    ai_output = json.loads(result["response"])

    try:
        validate(instance=ai_output, schema=schema)
        validation_status = "PASSED"
    except ValidationError:
        validation_status = "FAILED"

    # 9. Collect metrics
    row = {
        "run": run_number,
        "model": result["model"],
        "temperature": TEMPERATURE,
        "input_tokens": result["prompt_eval_count"],
        "output_tokens": result["eval_count"],
        "ollama_duration_seconds": result["total_duration"] / 1e9,
        "client_latency_seconds": round(client_latency, 3),
        "validation": validation_status,
        "response": result["response"]
    }

    results.append(row)

    print("Input tokens:", row["input_tokens"])
    print("Output tokens:", row["output_tokens"])
    print("Client latency:", row["client_latency_seconds"], "seconds")
    print("Validation:", validation_status)

# 10. Save results to CSV
with open("results.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\nEXPERIMENT COMPLETED")
print("Total runs:", len(results))
print("Results saved to results.csv")
