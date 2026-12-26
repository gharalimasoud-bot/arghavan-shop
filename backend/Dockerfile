FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home app
COPY --chown=app:app . .
USER app
CMD ["gunicorn","config.wsgi:application","--bind","0.0.0.0:8000","--workers","2"]
