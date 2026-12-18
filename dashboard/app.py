from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

PREDICTION_FILE = ROOT / "results" / "cicids2017_ddos_predictions.csv"
MODEL_FILE = ROOT / "results" / "notebook05" / "reports" / "all_4_models_test_summary.csv"
CHART_DIR = ROOT / "results" / "notebook05" / "charts"

st.set_page_config(
    page_title="IDS Dashboard - CICIDS2017",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ HỆ THỐNG PHÁT HIỆN XÂM NHẬP MẠNG IDS")
st.caption("Machine Learning-based Intrusion Detection System | CICIDS2017")

st.markdown("""
Hệ thống sử dụng các thuật toán Machine Learning để phân tích
lưu lượng mạng và nhận diện hoạt động bất thường.
""")

if not PREDICTION_FILE.exists():
    st.error(f"Không tìm thấy file: {PREDICTION_FILE}")
    st.stop()

df = pd.read_csv(PREDICTION_FILE)
df.columns = df.columns.str.strip()

required = ["Predicted_Label", "Actual_Label", "Correct"]
missing = [col for col in required if col not in df.columns]

if missing:
    st.error(f"File dự đoán thiếu các cột: {missing}")
    st.stop()

df["Correct"] = (
    df["Correct"].astype(str).str.lower()
    .isin(["true", "1", "yes"])
)

total = len(df)
correct = int(df["Correct"].sum())
wrong = total - correct
accuracy = correct / total * 100 if total else 0

st.sidebar.header("Điều khiển")
st.sidebar.write("Nguồn: CICIDS2017 DDoS Demo")
st.sidebar.write(f"Số mẫu: {total:,}")

labels = sorted(df["Predicted_Label"].dropna().unique())
selected_labels = st.sidebar.multiselect(
    "Lọc loại lưu lượng dự đoán",
    labels,
    default=labels
)

filtered = df[df["Predicted_Label"].isin(selected_labels)].copy()

st.header("1. Tổng quan kết quả")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tổng số luồng", f"{total:,}")
c2.metric("Dự đoán đúng", f"{correct:,}")
c3.metric("Dự đoán sai", f"{wrong:,}")
c4.metric("Accuracy demo", f"{accuracy:.2f}%")

st.divider()

st.header("2. Thống kê loại lưu lượng")

left, right = st.columns(2)

with left:
    st.markdown("**Nhãn dự đoán**")
    st.bar_chart(df["Predicted_Label"].value_counts())

with right:
    st.markdown("**Nhãn thực tế**")
    st.bar_chart(df["Actual_Label"].value_counts())

st.divider()

st.header("3. Ma trận nhầm lẫn")

matrix = pd.crosstab(
    df["Actual_Label"],
    df["Predicted_Label"],
    rownames=["Thực tế"],
    colnames=["Dự đoán"]
)

st.dataframe(matrix, use_container_width=True)

st.divider()

st.header("4. Kết quả dự đoán chi tiết")

filtered["Kết quả"] = filtered["Correct"].map({
    True: "Đúng",
    False: "Sai"
})

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "📥 Tải kết quả dự đoán CSV",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="ids_predictions.csv",
    mime="text/csv"
)

st.divider()

st.header("5. So sánh các mô hình Machine Learning")

if MODEL_FILE.exists():
    models = pd.read_csv(MODEL_FILE)

    metric_columns = [
        "Model", "Accuracy", "Macro_Precision",
        "Macro_Recall", "Macro_F1", "Weighted_F1"
    ]

    available = [c for c in metric_columns if c in models.columns]

    st.dataframe(
        models[available],
        use_container_width=True,
        hide_index=True
    )

    if "Model" in models.columns and "Macro_F1" in models.columns:
        st.markdown("**So sánh Macro F1-score**")
        st.bar_chart(models.set_index("Model")[["Macro_F1"]])
else:
    st.warning("Chưa tìm thấy file so sánh mô hình.")

st.divider()

st.header("6. Biểu đồ đánh giá mô hình")

charts = [
    ("all_4_models_test_comparison.png",
     "So sánh hiệu suất 4 mô hình"),
    ("all_4_models_confusion_matrices.png",
     "Ma trận nhầm lẫn của 4 mô hình"),
    ("all_4_models_feature_importance.png",
     "Mức độ quan trọng của các đặc trưng"),
    ("final_evaluation_charts.png",
     "Biểu đồ đánh giá tổng hợp")
]

for filename, title in charts:
    chart_path = CHART_DIR / filename
    if chart_path.exists():
        st.subheader(title)
        st.image(str(chart_path), use_container_width=True)
    else:
        st.warning(f"Không tìm thấy biểu đồ: {filename}")

st.divider()

st.header("7. Thông tin hệ thống")

st.markdown("""
- **Bộ dữ liệu:** CICIDS2017
- **Bài toán:** Phát hiện xâm nhập mạng (IDS)
- **Mô hình sử dụng trong demo:** Random Forest
- **Các mô hình so sánh:** Logistic Regression, Random Forest,
  XGBoost và MLP.
- **Giao diện:** Streamlit
""")

st.caption("IDS Project | CICIDS2017 | Machine Learning")