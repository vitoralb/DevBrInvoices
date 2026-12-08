FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libharfbuzz0b \
    libpango1.0-dev \
    libpq-dev \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip \
    && grep -v -i -E '^[[:space:]]*BrazilFiscalReport\b' requirements.txt > /tmp/requirements-base.txt \
    && pip install --no-cache-dir -r /tmp/requirements-base.txt \
    && rm -f /tmp/requirements-base.txt

ARG BRAZIL_FISCAL_REPORT_CACHE_BUST=1
RUN echo "Installing latest BrazilFiscalReport (ref: ${BRAZIL_FISCAL_REPORT_CACHE_BUST})" \
    && pip install --no-cache-dir --upgrade "BrazilFiscalReport @ https://github.com/Engenere/BrazilFiscalReport/archive/refs/heads/main.tar.gz"

COPY . /app/
RUN SECRET_KEY=build-temp-key python manage.py collectstatic --noinput

EXPOSE 8080
