# Toxicity Score API

Fast API for chat toxicity scoring & moderation.

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](https://github.com/Kwaseda/toxicity-score-api/blob/main/LICENSE)
[![Hugging Face Space](https://img.shields.io/badge/Space-Hugging%20Face-orange.svg)](https://huggingface.co/spaces/Kwaseda/toxicity-score-api)
[![RapidAPI](https://img.shields.io/badge/API-RapidAPI-blue.svg)](https://rapidapi.com/Kwaseda/api/toxicity-score-api)

## Features

- Fine-tuned DistilBERT model for six toxicity categories plus **non-toxic**
- Fast inference via FastAPI + Uvicorn
- One threshold per label, tuned on a validation set and stored in `thresholds.json`
- Long comments are read in overlapping windows of 256 tokens
- Containerized with Docker, deployable on Hugging Face Spaces & RapidAPI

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
PORT=7860
TOXICITY_THRESHOLD=0.5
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

Empty text returns 400. Text longer than 10,000 characters returns 422.

## Results

Measured on 23,936 comments that were not used for training or for tuning thresholds. The comments are scored the way the API scores them: raw text, the thresholds in `thresholds.json`, long comments read in windows.

| Label | Positive comments | Precision | Recall | F1 | ROC AUC |
|---|---:|---:|---:|---:|---:|
| toxic | 2,294 | 0.82 | 0.81 | 0.81 | 0.982 |
| severe_toxic | 230 | 0.45 | 0.55 | 0.49 | 0.991 |
| obscene | 1,258 | 0.79 | 0.84 | 0.81 | 0.993 |
| threat | 71 | 0.35 | 0.56 | 0.44 | 0.980 |
| insult | 1,189 | 0.71 | 0.78 | 0.74 | 0.986 |
| identity_hate | 217 | 0.48 | 0.59 | 0.53 | 0.991 |
| Any label | 2,422 | 0.86 | 0.80 | 0.83 | |

Macro F1 across the six labels is 0.64 and mean ROC AUC is 0.987. Of the 23,936 comments, 314 clean ones are flagged and 489 toxic ones are missed.

To reproduce the table, install pandas and scikit-learn, download `train.csv` from the [Jigsaw Toxic Comment Classification Challenge](https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge) and run:

```bash
python training/evaluate.py path/to/train.csv
```

## Limitations

Check these before you use the scores to act against a user.

- Identity terms raise scores. "I am a gay man and proud of it." is flagged as `identity_hate`, and "I am a Muslim and I love my family." is flagged as `toxic`. Both are false alarms.
- Negation is missed. "You are not an idiot." scores 0.93 for `toxic`.
- Obfuscated spelling gets through. "you are an 1d10t" is classified as `non_toxic`.
- Figures of speech can be read literally. "I will kill this bug tonight." scores 0.97 for `threat`.
- Rare labels are weak. For `severe_toxic`, `threat` and `identity_hate`, about half of the flags or more are wrong.
- Neutral text lowers the score. An insult inside a long friendly paragraph scores lower than the same insult alone.
- Narrow training data. The model learned from English Wikipedia talk page comments. Test it on your own text before you rely on it.

Use it to sort comments for human review, not to remove content on its own.

## Training

`distilbert-base-uncased`, fine-tuned for six labels on the Jigsaw data (159,571 comments, split 70/15/15). Rare labels were oversampled, training stopped early on the validation set, and one threshold per label was then tuned on the same set. The full run is in [`training/train_toxicity_classifier.ipynb`](training/train_toxicity_classifier.ipynb). The scores printed there use a 0.5 threshold, so they differ from the table above.

## Tests

With the requirements installed and the model weights downloaded through Git LFS:

```bash
pip install pytest httpx
pytest
```

## Project Structure

```
toxicity-score-api
├── core_api_refactored.py       # Main FastAPI application
├── Dockerfile                   # Container definition
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables for configuration
├── .gitignore                   # Ignored files
├── tests/
│   └── test_api.py              # API tests
├── training/
│   ├── evaluate.py              # Reproduces the results table
│   └── train_toxicity_classifier.ipynb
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
