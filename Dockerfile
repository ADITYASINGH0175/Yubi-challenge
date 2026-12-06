FROM python:3.13.2-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir --no-deps -e .
CMD ["python", "-m", "yubi_portfolio.cli", "--days", "504", "--accounts", "50", "--seed", "42"]
