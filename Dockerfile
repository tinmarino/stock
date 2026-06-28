FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
HEALTHCHECK CMD python -c "import stock" || exit 1
CMD ["python", "-m", "stock.cli", "screen", "data/ibd_ejemplo.csv"]
