FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home runner && mkdir /app/out && chown runner /app/out

COPY tpf.py .
COPY data/ data/
COPY program/ program/

USER runner

ENTRYPOINT ["python", "tpf.py"]
CMD ["run"]
