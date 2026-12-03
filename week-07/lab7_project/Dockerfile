# The image of the credit default web service (Lab 7).
FROM python:3.12.16-slim

# Print Python's output at once, so that it appears in "docker logs" without delay.
ENV PYTHONUNBUFFERED=1

# The folder inside the image where the service lives.
WORKDIR /app

# The libraries first: this step is slow, and Docker can reuse it when only our code changes.
COPY requirements-service.txt .
RUN pip install --no-cache-dir -r requirements-service.txt

# The files that the service needs when it runs.
COPY config.yaml input_schema.json ./
COPY examples/ examples/
COPY export/ export/
COPY src/ src/

# The service listens on port 8000 inside the container.
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--pythonpath", "src", "app:app"]
