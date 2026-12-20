# SRE AI Lab: Local LLM Evaluation

## Objective

Compare local LLM performance on a Kubernetes incident analysis task using different model sizes and temperature settings.

The lab evaluates:
- Response consistency
- Token usage
- Execution time
- JSON Schema validation
- Response quality

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/download)
- Git
- personal laptop or vm

Run this command to install ollama in windows or use downlaod button on ollama website

irm https://ollama.com/install.ps1 | iex



## 2. Verify Ollama and download the models

Make sure Ollama is installed and running, then run:

```bash
ollama --version
ollama pull llama3.2:1b
ollama pull llama3.2:3b
ollama list
```

## 3. Install the Python dependency

Install the JSON Schema validation package:

```bash
pip install jsonschema
```

## 4. Run the experiment

The Python script `app.py` is included in the repository. After cloning the repository and installing the dependency, run:

```bash
python app.py
```

To test different configurations, open app.py and update the model and temperature variable values in the script.

The experiment compares four configurations, with five runs each:

| Experiment | Model | Temperature | Runs |
|---|---|---:|---:|
| 1 | llama3.2:1b | 0 | 5 |
| 2 | llama3.2:1b | 1 | 5 |
| 3 | llama3.2:3b | 0 | 5 |
| 4 | llama3.2:3b | 1 | 5 |

**Total: 20 inference runs.**

## Results

See the repository's `results.csv` and experiment output files for the recorded measurements and model responses.

Key metrics:
- Input and output tokens
- Client latency
- Response variation
- JSON Schema validation

## Key Finding

All 20 responses in the recorded experiment passed JSON Schema validation. However, valid JSON does not guarantee factual accuracy. Some responses contained unsupported assumptions or incorrect interpretations of the alert.

**Takeaway:** Validate both response structure and factual correctness before using LLM output in operational workflows.

## Notes

Results may vary depending on hardware, Ollama version, and model environment. The experiment uses a synthetic Kubernetes alert and is intended for learning and evaluation, not production incident response.
