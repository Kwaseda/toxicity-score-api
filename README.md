---
title: Toxicity Score API
emoji: 💬
colorFrom: indigo
colorTo: blue
sdk: docker
pinned: false
---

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
PORT=8000
TOXICITY_THRESHOLD=0.5
THRESHOLDS_PATH=./enhanced_toxic_comment_model/thresholds.json
```

### 3. Build and Run with Docker

```bash
docker build -t toxicity-api .
docker run -d -p 8000:8000 --name toxicity-api-container toxicity-api
```

### 4. Test the API

- **Health check**:

```bash
curl http://localhost:8000/health
```

- **Predict toxicity**:

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Your sample comment"}'
```

## Project Structure

```
toxicity-score-api/
├── core_api_refactored.py       # Main FastAPI application
├── Dockerfile                   # Container definitions
├── requirements.txt             # Python dependencies
├── .gitignore                   # Ignored files
├── .gitattributes               # Git attributes
├── LICENSE                      # Project license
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
