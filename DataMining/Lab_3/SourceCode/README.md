# Thư mục Source Code dùng để kiểm chứng lại kết quả trên tập dữ liệu MNIST, PHY và thực nghiệm riêng của nhóm trên tập dữ liệu USPS

- file `_code_.py` chứa các hàm đối thủ như Det, Ergun.
- file `main.py` chứa các hàm thuật toán của tác giả.

Cài đặt thư viện trước khi chạy: `pip install -r requirements.txt`

Điều chỉnh các tham số benchmark trong `main.py` trước khi chạy.

Chạy file `main.py` để thực hiện thực nghiệm: `python main.py`

Thời gian chạy phụ thuộc và sức mạnh của mỗi máy tính, chúng em có 2 file csv kết quả mà chúng em đã trình bày trong bài báo cáo.
- `fixed_alpha.csv`: Kết quả thực nghiệm trên cả 3 tập dữ liệu với `alpha` cố định.
- `fixed_k.csv`: Kết quả thực nghiệm trên cả 3 tập dữ liệu với `k` cố định.