FROM python:3.12-slim
WORKDIR /tests
ENV PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
LABEL project=shoplite
CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/reports/results.xml", "--html=/reports/report.html", "--self-contained-html"]
