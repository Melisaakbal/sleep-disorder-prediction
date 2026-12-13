# 1. Start from a small official Python image (same version as our venv)
FROM python:3.9-slim

# 2. Work inside /app in the container
WORKDIR /app

# 3. Install the libraries first (cached if requirements do not change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the app and the trained model
COPY app/ app/
COPY models/ models/

# 5. Flask listens on port 5001
EXPOSE 5001

# 6. Start the API
CMD ["python", "app/app.py"]