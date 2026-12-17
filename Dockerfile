# CPU image for the web interface and the experiment pipeline.
#   docker build -t turkce-sifre-analizi .
#   docker run -p 5000:5000 turkce-sifre-analizi
#   docker run turkce-sifre-analizi python scripts/reproduce.py --quick
# LLM providers: pass GEMINI_API_KEY with -e, or point OLLAMA_URL at a host Ollama server (e.g. http://host.docker.internal:11434).
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 HOST=0.0.0.0
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "run.py"]
