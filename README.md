## Demo Microservice Flask trên Kubernetes với Giám sát Prometheus & Grafana

Đây là dự án demo một ứng dụng microservice đơn giản (viết bằng Python Flask) được triển khai trên cụm Kubernetes (sử dụng Minikube) và được giám sát bởi Prometheus và Grafana.

# 🎯 Mục tiêu Demo

Chạy một ứng dụng web có giao diện.

Mỗi lần truy cập, ứng dụng sẽ tăng một bộ đếm http_requests_total.

Ứng dụng "xuất" (expose) bộ đếm đó tại endpoint /metrics.

Prometheus sẽ thu thập (scrape) dữ liệu từ endpoint /metrics.

Grafana sẽ trực quan hóa dữ liệu đó trên biểu đồ.

# 🛠️ Yêu cầu cài đặt

Trước khi bắt đầu, bạn cần cài đặt các công cụ sau:

Docker Desktop: Nền tảng để chạy container. (Hãy đảm bảo nó đang ở trạng thái "Running")

Minikube: Để tạo cluster Kubernetes local.

kubectl: Công cụ dòng lệnh để tương tác với Kubernetes.

Helm: Trình quản lý gói cho Kubernetes.

(Nếu bạn dùng Windows, hãy sử dụng PowerShell. Nếu bạn dùng Mac/Linux, hãy dùng Terminal.)

🚀 Bước 1: Khởi động "Phòng Thí Nghiệm"

Chạy Docker Desktop: Đảm bảo ứng dụng Docker Desktop đang chạy.

Khởi động Minikube:

# Lệnh này tạo cluster K8s của bạn bên trong Docker
minikube start --driver=docker


Đợi cho đến khi Minikube báo Done! kubectl is now configured...

📦 Bước 2: Build Image Ứng dụng (v3)

Trỏ Terminal vào Docker của Minikube:
Quan trọng: Bước này đảm bảo image được build thẳng vào cluster K8s thay vì build ra máy chủ Windows/Mac của bạn.

Nếu dùng PowerShell (Windows):

minikube -p minikube docker-env --shell powershell | Invoke-Expression


Nếu dùng Bash (Mac/Linux):

eval $(minikube -p minikube docker-env)


Build Image:
Từ thư mục gốc của dự án (chứa Dockerfile), chạy lệnh sau:

# Chúng ta tag image là "demo-app:v3"
docker build -t demo-app:v3 .


☸️ Bước 3: Triển khai Ứng dụng lên Kubernetes

Sửa file deployment.yaml:
Đảm bảo dòng image: trong file deployment.yaml của bạn đang trỏ đến demo-app:v3.

# ...
spec:
  containers:
  - name: demo-app
    image: demo-app:v3  # <-- Đảm bảo đây là v3
    imagePullPolicy: IfNotPresent
# ...


Áp dụng Cấu hình:

kubectl apply -f deployment.yaml


Lệnh này sẽ tạo ra Deployment và Service cho ứng dụng.

Kiểm tra:

kubectl get pods


Bạn sẽ thấy 2 pod có tên demo-app-deployment-... chuyển sang trạng thái Running (1/1).

📊 Bước 4: Cài đặt "Trạm Quan Sát" (Prometheus & Grafana)

Thêm kho lưu trữ Helm:

helm repo add prometheus-community [https://prometheus-community.github.io/helm-charts](https://prometheus-community.github.io/helm-charts)
helm repo update


Nếu gặp lỗi context deadline exceeded, hãy kiểm tra lại mạng (VPN, Firewall) và thử lại.

Cài đặt Gói Giám sát:

# Cài đặt vào một namespace (khu vực) riêng tên là "monitoring"
helm install prometheus prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace


Việc này sẽ mất vài phút. Helm sẽ tự động cấu hình Prometheus để "cào" (scrape) metrics từ service của bạn nhờ vào annotations trong file deployment.yaml.

Kiểm tra:

kubectl get pods -n monitoring


Đợi cho đến khi TẤT CẢ các pod (prometheus, grafana, alertmanager...) đều ở trạng thái Running.

📈 Bước 5: Thực hiện Demo

Để demo, bạn sẽ cần mở 3 cửa sổ Terminal/PowerShell riêng biệt.

🖥️ Terminal 1: Mở đường hầm tới Grafana

Mở đường hầm để truy cập giao diện Grafana (đang chạy trong cluster).

# Chuyển tiếp cổng 3000 của máy bạn vào cổng 80 của Grafana
kubectl --namespace monitoring port-forward svc/prometheus-grafana 3000:80


(Để yên cửa sổ này, không đóng)

🖥️ Terminal 2: Mở đường hầm tới Ứng dụng Demo

Mở đường hầm để truy cập ứng dụng Flask của bạn (đang chạy ở namespace default).

# Chuyển tiếp cổng 8080 của máy bạn vào cổng 80 của ứng dụng
kubectl port-forward svc/demo-app-service 8080:80


(Để yên cửa sổ này, không đóng)

🖥️ Terminal 3: Lấy Mật khẩu

Dùng cửa sổ này để chạy các lệnh khác (nếu cần).

Lấy Mật khẩu Grafana:

Nếu dùng PowerShell (Windows):

[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($(kubectl get secret --namespace monitoring prometheus-grafana -o jsonpath='{.data.admin-password}')))


Nếu dùng Bash (Mac/Linux):

kubectl get secret --namespace monitoring prometheus-grafana -o jsonpath="{.data.admin-password}" | base64 --decode ; echo


(Hãy copy mật khẩu này)

🚀 Bắt đầu Demo!

Truy cập Grafana:

Mở trình duyệt: http://localhost:3000

Username: admin

Password: (Dán mật khẩu bạn vừa lấy)

Truy vấn Metric:

Trong Grafana, nhấp vào icon Explore (la bàn).

Trong ô "Metrics browser", gõ http_requests_total và chọn nó.

Nhấn nút "Run query". Ban đầu biểu đồ sẽ trống.

Tạo Traffic:

Mở một tab trình duyệt mới.

Truy cập http://localhost:8080. Bạn sẽ thấy trang web demo đẹp đẽ.

Nhấn F5 (Refresh) trang này 5-10 lần.

Xem Kết quả:

Quay lại tab Grafana (localhost:3000).

Nhấn "Run query" một lần nữa.

Kết quả: Bạn sẽ thấy biểu đồ hiển thị số lượng request đã tăng lên.

🧹 Dọn dẹp

Sau khi demo xong, bạn có thể dọn dẹp như sau:

# Dừng cluster (sẽ tắt mọi thứ, nhưng vẫn giữ lại cấu hình)
minikube stop

# Hoặc xóa hoàn toàn (sẽ xóa sạch mọi thứ bạn đã cài)
minikmube delete
