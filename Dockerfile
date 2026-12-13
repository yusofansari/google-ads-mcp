# Local (stdio) MCP server: lists the tools without any Google settings.
# To call the tools, pass GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET and GOOGLE_REFRESH_TOKEN and GADS_DEVELOPER_TOKEN
# with -e, for example: docker run -i --rm -e GOOGLE_REFRESH_TOKEN=... image
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["python", "google_ads/stdio.py"]
