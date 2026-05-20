FROM m.daocloud.io/docker.io/library/python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ fastapi uvicorn aiohttp

COPY browser/ /app/browser/
COPY scripts/ /app/scripts/
COPY __init__.py /app/
COPY server.py /app/
COPY gateway.py /app/

RUN mkdir -p /app/screenshots /app/data

EXPOSE 18789

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "18789"]