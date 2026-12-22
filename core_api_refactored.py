import os
import logging
import uuid
from typing import Any, Dict, List
import json

import torch
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from contextlib import asynccontextmanager
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# --------------------------------------------------
class Settings(BaseSettings):
    # Each field can be set by an environment variable of the same name, such as MODEL_DIR
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", protected_namespaces=("settings_",))

    model_dir: str = "./enhanced_toxic_comment_model"  # Path to the model directory
    max_length: int = 256  # Tokens the model reads at a time
    port: int = 7860  # Port for the FastAPI server
    toxicity_threshold: float = 0.5  # Used only for labels missing from thresholds.json

settings = Settings()

# --------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Longest comment in the Jigsaw training data is 5,000 characters
MAX_CHARS = 10_000
# Tokens shared by neighbouring windows, so a phrase on a boundary is read whole once
WINDOW_OVERLAP = 32

class TextInput(BaseModel):
    text: str = Field(..., max_length=MAX_CHARS, examples=["Your comment here."])

class PredictionSummary(BaseModel):
    request_id: str
    overall_score: float
    classification: str
    confidence: float
    category_scores: Dict[str, float]

# --------------------------------------------------
class ToxicityPredictor:
    def __init__(self, model_path: str, device: torch.device = None) -> None:
        self.model_path = model_path
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer: AutoTokenizer = None
        self.model: AutoModelForSequenceClassification = None
        self.labels: List[str] = []
        self.thresholds: Dict[str, float] = {}

    def load(self) -> None:
        logger.info(f"Loading tokenizer & model from {self.model_path}")
        if not os.path.isdir(self.model_path):
            raise FileNotFoundError(f"Model directory not found: {self.model_path}")

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_path)
        self.model.to(self.device)
        self.model.eval()

        # Pull the labels out of the saved config
        self.labels = [self.model.config.id2label[i] for i in range(self.model.config.num_labels)]  

        # Load the per-label toxicity thresholds
        thresholds_path = os.path.join(self.model_path, "thresholds.json")
        if os.path.exists(thresholds_path):
            with open(thresholds_path, "r") as f:
                self.thresholds = json.load(f)
            logger.info(f"Loaded toxicity thresholds: {self.thresholds}")
        else:
            # uniform threshold fallback
            self.thresholds = {label: settings.toxicity_threshold for label in self.labels}
            logger.warning(f"No thresholds file found. Using uniform threshold: {settings.toxicity_threshold}")

        logger.info(f"Model loaded on device: {self.device} with labels: {self.labels}")

    def scores(self, text: str) -> Dict[str, float]:
        # The model reads max_length tokens at a time. Longer comments are split
        # into windows, and each label keeps its highest score.
        inputs = self.tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=settings.max_length,
            stride=WINDOW_OVERLAP,
            return_overflowing_tokens=True,
            return_tensors="pt",
        )
        inputs.pop("overflow_to_sample_mapping", None)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.sigmoid(logits).amax(dim=0).cpu().numpy()

        return {self.labels[i]: round(float(probs[i]), 4) for i in range(len(self.labels))}

    def predict_summary(self, text: str) -> PredictionSummary:
        category_scores = self.scores(text)

        # Labels whose score reaches their own threshold
        flagged = [
            lbl for lbl, score in category_scores.items()
            if score >= self.thresholds.get(lbl, settings.toxicity_threshold)
        ]

        top = max(flagged or category_scores, key=category_scores.get)
        score = category_scores[top]

        if flagged:
            classification, confidence = top, score
        else:
            classification, confidence = "non_toxic", round(1.0 - score, 4)

        return PredictionSummary(
            request_id=str(uuid.uuid4()),
            overall_score=score,
            classification=classification,
            confidence=confidence,
            category_scores=category_scores,
        )

# instantiate predictor
predictor = ToxicityPredictor(model_path=settings.model_dir)

# ----------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: load model
    predictor.load()
    yield

    # Clean-up logic after app shutdown
    torch.cuda.empty_cache()
    logger.info("Resources cleaned up.")

# --------------------------------------------------
app = FastAPI(title="Toxicity Detection API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
# --------------------------------------------------

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

@app.get("/", tags=["Health"])
async def root() -> Dict[str, Any]:
    return {"message": "API is up and running. This model classifies only toxic comments with six categories. 'non_toxic' is used if none meet the toxicity threshold."}

@app.get("/health", tags=["Health"])
async def health() -> Dict[str, Any]:
    return {"model_loaded": predictor.model is not None, "device": str(predictor.device)}

@app.post("/predict", response_model=PredictionSummary, tags=["Inference"])
async def predict(input_data: TextInput) -> PredictionSummary:
    if not input_data.text.strip():
        raise HTTPException(400, "Empty input")
    return predictor.predict_summary(input_data.text)

# --------------------------------------------------
# CLI entrypoint
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("core_api_refactored:app", host="0.0.0.0", port=settings.port, log_level="info")
