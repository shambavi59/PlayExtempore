FROM python:3.11-slim

WORKDIR /app

# ffmpeg + libsndfile1 are required by librosa/soundfile and audio conversion.
# Remove openjdk if not using local LanguageTool to save ~300MB image size.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && python -m spacy download en_core_web_sm

COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
