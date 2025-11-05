from flask import Flask, Response, render_template  # <-- Thêm render_template
from prometheus_client import Counter, generate_latest, REGISTRY

app = Flask(__name__)

# Tạo một bộ đếm (Counter) - Không thay đổi
http_requests_total = Counter('http_requests_total', 'Total HTTP Requests')


@app.route('/')
def home():
    # Mỗi lần trang chủ được truy cập, tăng bộ đếm lên 1
    http_requests_total.inc()

    # Thay vì trả về text, chúng ta trả về file HTML
    return render_template('index.html')


@app.route('/metrics')
def metrics():
    # Hàm này không thay đổi
    return Response(generate_latest(REGISTRY), mimetype='text/plain')


if __name__ == '__main__':
    # Chạy ứng dụng trên cổng 5000 - Không thay đổi
    app.run(host='0.0.0.0', port=5000)