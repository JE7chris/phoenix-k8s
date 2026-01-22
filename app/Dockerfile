# 1. 地基：基于官方的 Python 轻量级镜像
FROM python:3.9-slim

# 2. 搬家：设置容器内的工作目录
WORKDIR /app

# 3. 复制：把当前目录下的所有文件，拷贝到容器的 /app 目录
COPY . /app

# 4. 依赖：在容器里安装 Flask (我们不需要 venv 了，因为容器本身就是隔离的)
RUN pip install flask prometheus-flask-exporter redis

# 5. 暴露：告诉外界，我要用 5000 端口
EXPOSE 5000

# 6. 启动：容器启动时执行的命令
CMD ["python", "app.py"]
