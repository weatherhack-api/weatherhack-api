FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY . .

# Expose ports for FastAPI (8000) and Streamlit (7860 - default HF Space port)
EXPOSE 8000
EXPOSE 7860

# Command to run both FastAPI and Streamlit
# We use & to run FastAPI in background and streamlit in foreground
CMD uvicorn main:app --host 0.0.0.0 --port 8000 & streamlit run app.py --server.port 7860 --server.address 0.0.0.0
