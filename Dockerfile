FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 TZ=America/Sao_Paulo
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY spsvc ./spsvc
# Ao ligar: atualiza o banco (seguro rodar sempre) e sobe o servidor
CMD flask --app spsvc atualizar-banco && gunicorn -w 3 -b 0.0.0.0:8000 "spsvc:create_app()"
