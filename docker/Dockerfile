FROM python:3.12.14-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp \
    OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MPLCONFIGDIR=/tmp/matplotlib
RUN apt-get update && apt-get install -y --no-install-recommends lammps \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements-physics.txt /app/requirements-physics.txt
COPY docker/requirements-worker.txt /app/docker/requirements-worker.txt
RUN pip install --no-cache-dir -r docker/requirements-worker.txt \
    && useradd --uid 10001 --create-home --home-dir /tmp/carbonlab carbonlab
COPY src/__init__.py /app/src/__init__.py
COPY src/contracts /app/src/contracts
COPY src/science /app/src/science
COPY src/security /app/src/security
COPY src/worker /app/src/worker
COPY potentials /app/potentials
USER 10001:10001
WORKDIR /job
ENTRYPOINT ["python", "-m", "src.worker.entrypoint"]
ENV PYTHONPATH=/app
