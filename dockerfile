# Sử dụng base image là Python 3.9
FROM python:3.9-slim

# Đặt thư mục làm việc trong container
WORKDIR /app

# Sao chép file requirements và cài đặt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép toàn bộ code vào
COPY . .

# Chỉ định cổng mà container sẽ lắng nghe
EXPOSE 5000

# Lệnh để chạy ứng dụng
CMD ["python", "app.py"]