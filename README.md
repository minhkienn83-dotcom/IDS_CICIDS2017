\# HỆ THỐNG PHÁT HIỆN XÂM NHẬP MẠNG – CICIDS2017



\## 1. Giới thiệu



Đề tài xây dựng hệ thống phát hiện xâm nhập mạng (Intrusion Detection System – IDS) ứng dụng các thuật toán học máy trên bộ dữ liệu CICIDS2017.



Mục tiêu là phân tích lưu lượng mạng, trích xuất đặc trưng và phân loại các luồng mạng nhằm hỗ trợ nhận diện hoạt động bất thường.



\## 2. Cấu trúc dự án



\- `configs/`: Các tệp cấu hình của dự án.

\- `data/`: Thư mục dữ liệu đầu vào.

\- `demo/`: Mã nguồn và tài liệu minh họa chạy thử hệ thống.

\- `models/`: Các mô hình học máy đã được huấn luyện.

\- `notebooks/`: Các notebook thực hiện phân tích, tiền xử lý, huấn luyện và đánh giá mô hình.

\- `results/`: Kết quả thực nghiệm, biểu đồ và báo cáo đánh giá.



\## 3. Quy trình thực hiện



1\. Phân tích và khám phá bộ dữ liệu CICIDS2017.

2\. Tiền xử lý dữ liệu và lựa chọn đặc trưng.

3\. Huấn luyện các mô hình học máy.

4\. Tối ưu hóa tham số và đánh giá mô hình.

5\. Sử dụng mô hình đã huấn luyện để dự đoán lưu lượng mạng thực tế trong phần demo.



\## 4. Các mô hình sử dụng



Dự án thử nghiệm bốn mô hình:



\- Logistic Regression.

\- Random Forest.

\- XGBoost.

\- Multi-Layer Perceptron (MLP).



Các mô hình được so sánh dựa trên những chỉ số đánh giá phân loại như Accuracy, Precision, Recall và F1-score.



\## 5. Hướng dẫn chạy demo



\### Yêu cầu



\- Python.

\- Các thư viện: `joblib`, `numpy`, `pandas`, `scikit-learn`.

\- CICFlowMeter để chuyển đổi dữ liệu PCAP thành CSV.



\### Thực hiện



\*\*Bước 1:\*\* Sử dụng CICFlowMeter để trích xuất đặc trưng từ tệp PCAP và tạo tệp CSV.



\*\*Bước 2:\*\* Mở PowerShell tại thư mục gốc dự án.



\*\*Bước 3:\*\* Chạy chương trình dự đoán:



```powershell

python .\\demo\\predict\_ids.py --input "đường\_dẫn\_đến\_file\_Flow.csv"

```



Có thể chỉ định vị trí lưu kết quả:



```powershell

python .\\demo\\predict\_ids.py --input "đường\_dẫn\_đến\_file\_Flow.csv" --output ".\\results\\demo\_predictions.csv"

```



Demo hiện sử dụng mô hình Random Forest đã huấn luyện với 67 đặc trưng được lựa chọn.



\## 6. Kết quả và hạn chế



Dự án lưu trữ kết quả huấn luyện, đánh giá mô hình, biểu đồ và báo cáo trong thư mục `results/`.



Trong thử nghiệm với lưu lượng SSH thất bại, các luồng đầu vào đều được mô hình phân loại là BENIGN. Kết quả này cho thấy mô hình vẫn còn hạn chế trong việc nhận diện một số hoạt động bất thường và cần được tiếp tục cải thiện.



\## 7. Công nghệ sử dụng



\- Python.

\- Jupyter Notebook.

\- CICIDS2017.

\- CICFlowMeter.

\- Scikit-learn.

\- Random Forest, Logistic Regression, XGBoost và MLP.

