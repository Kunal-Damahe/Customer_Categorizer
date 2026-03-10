FROM python:3.9

WORKDIR /app

COPY requirements.txt .

RUN pip install --upgrade pip
RUN pip install requirements.txt

COPY . .

EXPOSE 8063

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8063"]