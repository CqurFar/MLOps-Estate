FROM python:3.11.5-slim-bullseye

WORKDIR /inference

# Install packages for LightGBM
RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*
# Download dependencies as a separate step to take advantage of Docker's caching.
# Leverage a cache mount to .cache/pip to speed up subsequent builds.
# Leverage a bind mount to requirements.txt to avoid having to copy them into this layer.
RUN --mount=type=cache,target=.cache/pip \
    --mount=type=bind,source=./src/inference/requirements.txt,target=/inference/requirements.txt \
    pip install pip==23.2.1 \
    && pip install -r /inference/requirements.txt

# Copy the source code and .env into the container.
COPY ./src/inference/app.py /inference
COPY ./src/inference/schemas.py /inference

# Run the application.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "80"]