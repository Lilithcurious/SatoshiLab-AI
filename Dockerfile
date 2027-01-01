FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --uid 10001 --create-home lab && mkdir /output && chown lab /output
COPY --chown=lab:lab satoshilab ./satoshilab
COPY --chown=lab:lab tests ./tests
USER lab
CMD ["python", "-m", "satoshilab.evolve", "--output", "/output"]
