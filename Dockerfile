FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8550

CMD ["python", "-m", "flet", "run", "main.py", "--web", "--port", "8550", "--host", "0.0.0.0"]
