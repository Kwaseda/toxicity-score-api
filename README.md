# Toxicity Score API

Fast API for chat toxicity scoring & moderation.

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](https://github.com/Kwaseda/toxicity-score-api/blob/main/LICENSE)
[![Hugging Face Space](https://img.shields.io/badge/Space-Hugging%20Face-orange.svg)](https://huggingface.co/spaces/Kwaseda/toxicity-score-api)
[![RapidAPI](https://img.shields.io/badge/API-RapidAPI-blue.svg)](https://rapidapi.com/Kwaseda/api/toxicity-score-api)

## Features

- Fine-tuned DistilBERT model for six toxicity categories plus **non-toxic**
- Fast inference via FastAPI + Uvicorn
- Containerized with Docker, deployable on Hugging Face Spaces & RapidAPI
- Configurable thresholds and batch support

## Quickstart

### 1. Clone the Repository

```bash
git clone https://github.com/Kwaseda/toxicity-score-api.git
cd toxicity-score-api
```

### 2. Configure Environment

Create or update the `.env` file with your settings:

```dotenv
MODEL_DIR=./enhanced_toxic_comment_model
MAX_LENGTH=256
BATCH_LIMIT=100
PORT=7860
TOXICITY_THRESHOLD=0.5
THRESHOLDS_PATH=./enhanced_toxic_comment_model/thresholds.json
```

### 3. Build and Run with Docker

```bash
docker build -t toxicity-api .
docker run -d -p 7860:7860 --name toxicity-api-container toxicity-api
```

### 4. Test the API

- **Health check**:

```bash
curl http://localhost:7860/health
```

- **Predict toxicity**:

```bash
curl -X POST http://localhost:7860/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Your sample comment"}'
```

Example response for `"Your code is garbage."` (`request_id` differs on every call):

```json
{
  "request_id": "a122d694-1203-4b2d-8d31-48f0559efb5c",
  "overall_score": 0.2328,
  "classification": "non_toxic",
  "confidence": 0.7672,
  "category_scores": {
    "toxic": 0.2328,
    "severe_toxic": 0.0022,
    "obscene": 0.0189,
    "threat": 0.0057,
    "insult": 0.0526,
    "identity_hate": 0.0124
  }
}
```

`classification` is `non_toxic` when no label reaches its threshold in `thresholds.json`. `overall_score` is then the highest label score.

## Project Structure

```
toxicity-score-api
├── core_api_refactored.py       # Main FastAPI application
├── Dockerfile                   # Container definition
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables for configuration
├── .gitignore                   # Ignored files
└── enhanced_toxic_comment_model/
    ├── config.json
    ├── model.safetensors
    ├── thresholds.json
    ├── tokenizer_config.json
    ├── tokenizer.json
    ├── special_tokens_map.json
    └── vocab.txt
```

## License

This project is licensed under the **Apache License 2.0**. See [LICENSE](https://github.com/Kwaseda/toxicity-score-api/blob/main/LICENSE) for details.

---

*Built in public by Dominic Jesse Kwame Addo (Kwame Aseda)*
