# The image of the credit default web service (Lab 7; Lab 8: a user without root rights,
# one processor thread per prediction, a folder for the logs, and labels).
FROM python:3.12.16-slim

# Print Python's output at once, so that it appears in "docker logs" without delay.
ENV PYTHONUNBUFFERED=1

# The folder inside the image where the service lives.
WORKDIR /app

# The libraries first: this step is slow, and Docker can reuse it when only our code changes.
COPY requirements-service.txt .
RUN pip install --no-cache-dir -r requirements-service.txt

# One processor thread for each prediction (Labs 6 and 7).
ENV OMP_NUM_THREADS=1

# A user without administrator rights, who runs the service.
RUN useradd --create-home appuser

# The files that the service needs when it runs (.dockerignore keeps Python's cache files out).
COPY config.yaml input_schema.json ./
COPY examples/ examples/
COPY export/ export/
COPY src/ src/

# The folder of the prediction logs belongs to appuser, so that the service can write its logs there.
RUN mkdir logs && chown appuser logs
USER appuser

# The service listens on port 8000 inside the container.
EXPOSE 8000
# Labels: which commit of the project and which model version the image holds. "docker build" gives the values
# with --build-arg (Part G of Lab 8); without them, the labels say "unknown".
ARG GIT_COMMIT=unknown
ARG MODEL_VERSION=unknown
LABEL org.opencontainers.image.revision=$GIT_COMMIT model.name=credit-default model.version=$MODEL_VERSION
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--pythonpath", "src", "app:app"]
