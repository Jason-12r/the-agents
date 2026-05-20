FROM m.daocloud.io/docker.io/library/python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ fastapi uvicorn

COPY worker.py /app/
COPY __init__.py /app/
COPY server.py /app/

RUN mkdir -p /app/workspace

EXPOSE 8081

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8081"]