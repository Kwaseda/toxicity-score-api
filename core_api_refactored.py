import os
import logging
import uuid
from typing import Any, Dict, List
import json

import torch
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from contextlib import asynccontextmanager
from pathlib import Path
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# --------------------------------------------------
import os
from dotenv import load_dotenv

load_dotenv()
MODEL_DIR = os.getenv("MODEL_DIR", "./enhanced_toxic_comment_model")

# --------------------------------------------------
class Settings(BaseSettings):
    model_dir: str = Field(default="./enhanced_toxic_comment_model", env="MODEL_DIR")  # Path to the model directory
    max_length: int = Field(256, env="MAX_LENGTH")  # Maximum input length for the model
    batch_limit: int = Field(100, env="BATCH_LIMIT") # Maximum batch size for predictions
    port: int = Field(8000, env="PORT") # Port for the FastAPI server
    toxicity_threshold: float = Field(0.5, env="TOXICITY_THRESHOLD")  # default numeric
    thresholds_path: Path = Field(Path("thresholds.json"), env="THRESHOLDS_PATH")
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# --------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# --------------------------------------------------
class TextInput(BaseModel):
    text: str = Field(..., example="Your comment here.")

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

    def predict_summary(self, text: str) -> PredictionSummary:
        inputs = self.tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=settings.max_length,
            return_tensors="pt",
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.sigmoid(logits)[0].cpu().numpy()

        category_scores = {
            self.labels[i]: round(float(probs[i]), 4) for i in range(len(self.labels))
        }

        # Get labels where score exceeds the threshold
        thresholded_positives = [
            lbl for lbl, score in category_scores.items()
            if score >= self.thresholds.get(lbl, 0.5)  # fallback to 0.5 if not found
        ]

        if thresholded_positives:
            classification = max(thresholded_positives, key=lambda l: category_scores[l])
            max_score = category_scores[classification]
        else:
            # No confident toxic label → fallback
            max_label = max(category_scores, key=lambda l: category_scores[l])
            max_score = category_scores[max_label]

            if max_score < 0.05:
                classification = "non_toxic"
            else:
                logger.info(
                    f"No label passed its threshold. Fallback to best-guess: '{max_label}' "
                    f"(score: {max_score}) for input: {text[:30]}..."
                )
                classification = max_label

        if classification == "non_toxic":
            overall_score = max(category_scores.values())
            confidence = 1.0 - overall_score  # low toxicity ⇒ high confidence in non-toxic
        else:
            overall_score = category_scores[classification]
            confidence = overall_score  # high toxicity ⇒ high confidence in that category

        # Round for display
        overall_score = round(overall_score, 4)
        confidence = round(confidence, 4)

        return PredictionSummary(
            request_id=str(uuid.uuid4()),
            overall_score=max_score,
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
    return {"model_loaded": hasattr(predictor, 'model'), "device": str(predictor.device)}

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
