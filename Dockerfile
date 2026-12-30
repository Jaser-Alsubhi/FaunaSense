FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

COPY project ./project

EXPOSE 8000

CMD ["uvicorn", "project.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
