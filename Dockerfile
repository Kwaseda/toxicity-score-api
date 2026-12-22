FROM python:3.13-slim-trixie

ENV PYTHONUNBUFFERED=1
ENV MODEL_DIR=/app/enhanced_toxic_comment_model

WORKDIR /app

# CPU-only torch: the Space has no GPU, and the default Linux wheel pulls gigabytes of CUDA libraries
COPY requirements.txt .
RUN pip install --no-cache-dir torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt

COPY core_api_refactored.py .
COPY enhanced_toxic_comment_model ./enhanced_toxic_comment_model

CMD ["uvicorn", "core_api_refactored:app", "--host", "0.0.0.0", "--port", "7860"]
