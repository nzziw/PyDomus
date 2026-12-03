# Base image: Python 3.13
FROM python:3.13-slim

# Prevent Python from writing .pyc files and disable output buffering so stdout/stderr show up in podman logs
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Set the working directory inside the container
WORKDIR /app/pydomus

# Copy the dependency file into the container
COPY requirements.txt .

# Install all the libraries required by the Django project
RUN pip install --no-cache-dir -r requirements.txt

# Copy the startup script (changes rarely, so it stays cached)
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Copy the Django application code into the container (changes often, so it comes last)
COPY pydomus/ .

# Extract plotly.js from the installed Python package so charts work without an internet connection
# (the file is served locally by the reverse proxy instead of a CDN)
RUN mkdir -p static/js && \
    python -c "from plotly.offline import get_plotlyjs; open('static/js/plotly.min.js', 'w').write(get_plotlyjs())"

# Document that the application listens on port 8000
EXPOSE 8000

#Command run when the container starts
# Runs migrations, collects static files, then starts Daphne (ASGI: HTTP + WebSockets)
CMD ["/entrypoint.sh"]