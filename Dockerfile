FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "flask==3.*" "gunicorn==23.*" "prometheus-client==0.*"
COPY app.py .
ARG VERSION=dev
ENV VERSION=$VERSION
USER 1000
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--worker-tmp-dir", "/dev/shm", "app:app"]
