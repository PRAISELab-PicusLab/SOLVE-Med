FROM nvidia/cuda:12.3.2-runtime-ubuntu22.04

WORKDIR /workspace
COPY requirements.txt .
RUN apt-get update && apt-get install -y git && \
    pip install --no-cache-dir -r requirements.txt

COPY . .
ENV HF_HUB_DISABLE_PROGRESS_BAR=1
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
