# Reproducible check environment: lint and tests run inside the image.
# Build:  docker build -t snake-checks .
# Run:    docker run --rm snake-checks
FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libegl1 libgl1 libglib2.0-0 libxkbcommon-x11-0 libdbus-1-3 \
        libfreetype6 libfontconfig1 libva2 libpulse0 libbrotli1 \
        binutils \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY . .

ENV QT_QPA_PLATFORM=offscreen

CMD ["uv", "run", "pytest", "-q"]