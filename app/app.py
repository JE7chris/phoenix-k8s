import os
import logging
import redis
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics

# 1. 配置日志 (SRE 必须看日志)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)

# 2. 初始化 Prometheus 监控
# 这会自动暴露 /metrics 接口供 Grafana 使用
metrics = PrometheusMetrics(app)

# 3. 配置 Redis 连接
# SRE 最佳实践：不要把 IP 写死在代码里，要从环境变量读取
# 如果 docker-compose 没传这个变量，默认用 localhost (方便本地调试)
redis_host = os.environ.get('REDIS_HOST', 'localhost')
redis_port = 6379

# 建立连接池
try:
    r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
except Exception as e:
    logging.error(f"Failed to initialize Redis config: {e}")

@app.route('/')
def home():
    try:
        # 业务逻辑：Redis 计数器自增
        # 如果 Redis 连不上，这里会报错，跳到 except
        count = r.incr('hits')
        
        return f"""
        <div style="text-align: center; margin-top: 50px; font-family: sans-serif;">
            <h1>🔥 Phoenix Project v4.0</h1>
            <p>Status: <span style="color: green;">Online</span></p>
            <p>Database (Redis): <span style="color: green;">Connected</span></p>
            <hr>
            <h2>Total Visits: {count}</h2>
            <p><small>Served by Container: {os.environ.get('HOSTNAME', 'local')}</small></p>
        </div>
        """
    except Exception as e:
        # 捕获错误，打印日志
        logging.error(f"Error connecting to Redis: {e}")
        # 返回 500，但在页面上显示清楚的原因
        return f"""
        <h1>⚠️ Service Error</h1>
        <p>Could not connect to Redis at: <b>{redis_host}</b></p>
        <p>Error details: {str(e)}</p>
        """, 500

@app.route('/status')
def status():
    """
    健康检查接口 (Health Check)
    SRE 用这个接口判断服务是不是还活着
    """
    return jsonify({
        "service": "Phoenix App",
        "version": "v4.0",
        "status": "UP",
        "redis_target": redis_host
    })

if __name__ == '__main__':
    # 监听所有网卡
    app.run(host='0.0.0.0', port=5000)
