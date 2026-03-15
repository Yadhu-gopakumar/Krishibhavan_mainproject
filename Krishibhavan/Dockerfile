FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system packages (Added Weasyprint dependencies: libpango & fonts)
RUN apt-get update && apt-get install -y \
    build-essential \
    libglib2.0-0 \
    libgirepository1.0-dev \
    libcairo2 \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libjpeg-dev \
    libpng-dev \
    zlib1g-dev \
    fonts-noto-core \
    fontconfig \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# Upgrading pip before installing requirements
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "krishibhavan.wsgi:application", "--bind", "0.0.0.0:8000"]
