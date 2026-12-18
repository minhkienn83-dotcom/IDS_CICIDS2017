# Network Intrusion Detection System (IDS) – CICIDS2017

## 1. Giới thiệu

Đây là chương trình mô phỏng hệ thống phát hiện xâm nhập mạng (Intrusion Detection System – IDS), được xây dựng dựa trên các thuật toán Machine Learning và bộ dữ liệu CICIDS2017.

Dự án tập trung vào việc ứng dụng các mô hình học máy để phân tích lưu lượng mạng, nhận diện các hành vi bất thường và phân loại những loại lưu lượng có dấu hiệu tấn công. Hệ thống cung cấp giao diện Terminal UI giúp người dùng thao tác, thực hiện phân tích file PCAP và theo dõi kết quả dự đoán trực tiếp.

## 2. Các chức năng chính

- **Phân tích file PCAP:** Cho phép người dùng lựa chọn file PCAP để đưa vào hệ thống phân tích.
- **Trích xuất đặc trưng mạng:** Sử dụng CICFlowMeter để chuyển đổi dữ liệu PCAP thành các đặc trưng luồng mạng.
- **Tiền xử lý dữ liệu:** Xử lý dữ liệu đầu vào theo cấu hình tương thích với các mô hình đã huấn luyện.
- **Phân loại lưu lượng mạng:** Sử dụng đồng thời 4 mô hình Machine Learning để dự đoán loại lưu lượng.
- **So sánh kết quả:** Hiển thị kết quả dự đoán của từng mô hình, độ tin cậy và mức độ đồng thuận giữa các mô hình.
- **Lưu trữ kết quả:** Xuất dữ liệu phân tích và thông tin kết quả để phục vụ việc kiểm tra, theo dõi và đánh giá.

## 3. Các mô hình Machine Learning

Hệ thống tích hợp 4 mô hình được huấn luyện trên bộ dữ liệu CICIDS2017:

| Mô hình | Thuật toán |
|---|---|
| Logistic Regression | Hồi quy Logistic |
| Random Forest | Rừng ngẫu nhiên |
| MLP | Mạng nơ-ron đa lớp |
| XGBoost | Extreme Gradient Boosting |

Các mô hình sử dụng **67 đặc trưng mạng** làm dữ liệu đầu vào và thực hiện phân loại trên 15 lớp lưu lượng.

## 4. Quy trình hoạt động

```text
        PCAP File
            |
            v
     CICFlowMeter
            |
            v
   Feature Extraction
            |
            v
    Data Preprocessing
            |
            v
    67 Network Features
            |
     +------+------+------+
     |      |      |      |
     v      v      v      v
    LR     RF     MLP   XGBoost
     |      |      |      |
     +------+------+------+
            |
            v
    Compare Predictions
            |
            v
       Display Results
            |
            v
      Export Reports
```

## 5. Giao diện Demo

Chương trình được xây dựng bằng Python và thư viện Textual, cung cấp giao diện Terminal UI với các khu vực chức năng:

- **Dashboard:** Giao diện tổng quan hệ thống.
- **Analyze PCAP:** Phân tích lưu lượng mạng từ file PCAP.
- **Models:** Hiển thị thông tin các mô hình Machine Learning.
- **History:** Theo dõi các phiên phân tích.
- **Settings:** Khu vực cấu hình hệ thống.

## 6. Thử nghiệm thực tế

Hệ thống đã được thử nghiệm với các file PCAP thu thập từ môi trường mạng mô phỏng sử dụng Kali Linux và Ubuntu Server.

Các kịch bản thử nghiệm bao gồm:

- **Benign Traffic:** Lưu lượng SSH thông thường.
- **Port Scan:** Quét các cổng TCP bằng Nmap.
- **SSH Brute Force:** Mô phỏng nhiều lần đăng nhập SSH không thành công.
- **ICMP Burst:** Tạo lưu lượng ICMP với tần suất cao.
- **Web Attack Simulation:** Gửi các HTTP request chứa chuỗi dữ liệu kiểm thử.

Kết quả thử nghiệm cho phép quan sát khả năng phân loại của từng mô hình, so sánh dự đoán và đánh giá mức độ đồng thuận giữa các thuật toán.

> **Lưu ý:** Kết quả hiển thị trong Demo là kết quả dự đoán của các mô hình. Các thử nghiệm PCAP tự tạo hiện chưa được đối chiếu đầy đủ với Ground Truth độc lập ở cấp độ từng flow. Vì vậy, tỷ lệ đồng thuận giữa các mô hình không đồng nghĩa với độ chính xác phát hiện tấn công.

## 7. Công nghệ sử dụng

- Python
- Machine Learning
- Scikit-learn
- XGBoost
- CICFlowMeter
- Textual
- Pandas
- Joblib
- PCAP / TCPDump
- Kali Linux
- Ubuntu Server

## 8. Mục tiêu dự án

Dự án được thực hiện nhằm nghiên cứu và ứng dụng Machine Learning trong lĩnh vực an toàn thông tin, đặc biệt là bài toán phát hiện xâm nhập mạng.

Thông qua việc tích hợp nhiều mô hình phân loại vào cùng một hệ thống, dự án hướng đến việc xây dựng một công cụ Demo IDS có khả năng phân tích lưu lượng mạng, đưa ra dự đoán và hỗ trợ so sánh kết quả giữa các thuật toán.

---

**Project:** Network Intrusion Detection System (IDS)  
**Dataset:** CICIDS2017  
**Language:** Python  
**Interface:** Terminal UI (Textual)