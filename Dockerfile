FROM python:3.10.16-slim AS base

WORKDIR /usr/src/app

COPY requirements.txt /usr/src/app

RUN pip install --no-cache-dir -r requirements.txt

FROM base AS frama
RUN apt-get update && apt-get install -y \
    build-essential \
    m4 \
    ocaml \
    git \
    wget \
    unzip \
    frama-c-base \
    && apt-get clean

FROM frama AS final

COPY --chown=www-data:www-data src /usr/src/app

RUN mkdir -p /usr/src/app && chmod -R 755 /usr/src/app

CMD ["tail", "-f", "/dev/null"]
