FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY netshield ./netshield
RUN pip install --no-cache-dir . && useradd --create-home --uid 10001 netshield
USER netshield
EXPOSE 8000
CMD ["uvicorn", "netshield.api:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
