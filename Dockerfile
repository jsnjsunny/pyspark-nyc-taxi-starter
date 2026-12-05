FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        openjdk-17-jre-headless \
        fonts-wqy-zenhei \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && ln -sfn "$$(dirname $$(dirname $$(readlink -f $$(which java))))" /usr/lib/jvm/java-home

ENV JAVA_HOME=/usr/lib/jvm/java-home
ENV PYTHONPATH=/work/src
ENV PYTHONUNBUFFERED=1
ENV SPARK_LOCAL_IP=127.0.0.1
WORKDIR /work

COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

CMD ["python", "scripts/smoke_check.py"]
