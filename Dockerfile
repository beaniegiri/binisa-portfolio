FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py auth.py config.py db.py schemas.py seed.py server.py ./
COPY static ./static

ENV HOST=0.0.0.0
ENV PORT=8000
ENV PORTFOLIO_DB_PATH=/app/data/portfolio.db
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["python", "app.py"]
