# Giải thích các file trong SourceCode

- *generate_mst_data.py*: để tạo ra bộ dữ liệu để tiến hành thực nghiệm bằng cách random ra 100 dòng thành file *mst_data.txt*
- *mst_data.txt*: bộ dữ liệu để tiến hành thực nghiệm
- *Kruskal.py*: Class Kruskal để chạy tìm cây khung cực tiểu bằng thuật toán Kruskal.
- *MST_NN.py*: Class MST_NN để chạy tìm cây khung cực tiểu bằng mạng Neuron ReLU thông qua ma trận trọng số.
- *mst_comparison.py*: File chạy để so sánh giữa thuật toán Kruskal và thuật toán MST_NN, xuất ra hai biểu đồ trong cùng thư mục.

Cài thư viện cần thiết bằng lệnh `pip install -r requirements.txt`

Để chạy thực nghiệm chỉ cần chạy lệnh `python mst_comparison.py`