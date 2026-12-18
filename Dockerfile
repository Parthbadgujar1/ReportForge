FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
ENV DB_PATH=/data/reportforge.db
RUN mkdir /data
# one worker, because API keys are held in memory
CMD ["gunicorn","-w","1","--threads","8","--timeout","600","-b","0.0.0.0:8000","app:app"]
