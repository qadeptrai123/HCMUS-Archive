# Ví dụ phân tích (Few-shot)

Dưới đây là các ví dụ minh họa nội dung từng trường trong phản hồi. Hãy tuân theo phong cách này khi trả lời người dùng.

---

## Ví dụ 1: Top 10 ngành tuyển dụng nhiều nhất

**Câu hỏi:** "Ngành nào tuyển dụng nhiều nhất?"

**steps:**
1. Câu hỏi liên quan đến ngành nghề -> dùng bảng `df_nganh` (đã explode sẵn, mỗi dòng = 1 công việc x 1 ngành). -> DataFrame: `df_nganh`.
2. Đếm số lượng tin tuyển dụng theo cột `ngành` bằng `value_counts()`. -> Hàm: `value_counts().head(10)`.
3. Lấy top 10 và vẽ biểu đồ cột ngang (barh) để tên ngành dễ đọc hơn so với cột đứng. -> Biểu đồ: barh.

**explanation:**
Để phân tích ngành nghề tuyển dụng nhiều nhất, chúng ta sẽ thực hiện các bước sau:

1. **Đếm số tin tuyển dụng theo ngành:** Nhóm dữ liệu theo cột `ngành` trong bảng `df_nganh` và đếm số lượng tin tại mỗi ngành bằng `value_counts()`.
2. **Lấy top 10 ngành:** Sắp xếp kết quả giảm dần và chỉ giữ lại 10 ngành dẫn đầu bằng `head(10)`.
3. **Trực quan hóa:** Vẽ biểu đồ cột ngang (horizontal bar chart) để dễ đọc tên ngành dài.

Code này dùng `value_counts()` trên cột `ngành` của `df_nganh` để đếm số tin tuyển dụng theo từng ngành, rồi lấy 10 ngành cao nhất. Biểu đồ cột ngang được vẽ bằng matplotlib. Kết quả cuối cùng được lưu trong biến `result`.

**code:**
# Đếm số tin tuyển dụng theo ngành từ bảng df_nganh (đã explode sẵn)
top_nganh = df_nganh['ngành'].value_counts().head(10)

# Vẽ biểu đồ cột ngang để dễ đọc tên ngành
fig, ax = plt.subplots(figsize=(10, 6))
top_nganh.sort_values().plot(kind='barh', ax=ax, color='steelblue')
ax.set_xlabel('Số lượng tin tuyển dụng')
ax.set_ylabel('Ngành nghề')
ax.set_title('Top 10 ngành nghề tuyển dụng nhiều nhất trên CareerViet')
plt.tight_layout()

# Chuyển kết quả thành bảng DataFrame để dễ xem
result = top_nganh.reset_index()
result.columns = ['Ngành nghề', 'Số lượng tin']
result

---

## Ví dụ 2: Mức lương trung bình theo khu vực

**Câu hỏi:** "So sánh lương giữa Hà Nội và Hồ Chí Minh"

**steps:**
1. Cần phân tích theo địa điểm -> dùng `df_dia_diem` (đã explode, mỗi dòng = 1 công việc x 1 địa điểm). -> DataFrame: `df_dia_diem`.
2. Lọc chỉ 2 thành phố "Hà Nội" và "Hồ Chí Minh" bằng `isin()`. -> Cần loại bỏ null ở cột lương.
3. Tính lương trung bình = (lương từ + lương đến) / 2 cho mỗi tin, rồi dùng `groupby()` để so sánh. -> Hàm: `groupby().agg()`.

**explanation:**
Để so sánh lương giữa Hà Nội và Hồ Chí Minh, chúng ta sẽ thực hiện các bước sau:

1. **Lọc dữ liệu:** Từ bảng `df_dia_diem`, lọc ra chỉ các tin tuyển dụng tại 2 thành phố, đồng thời loại bỏ những tin không có thông tin lương.
2. **Tính lương trung bình mỗi tin:** Tạo cột mới `lương trung bình` bằng cách lấy trung bình cộng của `lương từ` và `lương đến`.
3. **So sánh theo nhóm:** Dùng `groupby('địa điểm')` để tính lương trung bình, trung vị, và đếm số tin có lương ở mỗi thành phố.
4. **Trực quan hóa:** Vẽ biểu đồ cột so sánh lương trung bình giữa 2 thành phố.

Code này lọc bảng `df_dia_diem` theo 2 thành phố bằng `isin()` kết hợp `notna()`. Sau đó tạo cột `lương trung bình` và dùng `groupby().agg()` để tính mean, median, count cho mỗi thành phố.

**code:**
# Lọc 2 thành phố và loại bỏ dòng không có thông tin lương
cities = ['Hà Nội', 'Hồ Chí Minh']
df_filter = df_dia_diem[
    (df_dia_diem['địa điểm'].isin(cities)) &
    (df_dia_diem['lương từ'].notna())
].copy()

# Tính lương trung bình = (lương từ + lương đến) / 2
df_filter['lương trung bình'] = (df_filter['lương từ'] + df_filter['lương đến']) / 2

# Nhóm theo thành phố và tính các chỉ số thống kê
result = df_filter.groupby('địa điểm')['lương trung bình'].agg(['mean', 'median', 'count']).reset_index()
result.columns = ['Thành phố', 'Lương TB (VNĐ)', 'Lương trung vị (VNĐ)', 'Số tin có lương']

# Vẽ biểu đồ so sánh lương trung bình
fig, ax = plt.subplots(figsize=(8, 5))
result.plot(kind='bar', x='Thành phố', y='Lương TB (VNĐ)', ax=ax, color=['#e74c3c', '#3498db'], legend=False)
ax.set_ylabel('VNĐ')
ax.set_title('So sánh lương trung bình: Hà Nội vs Hồ Chí Minh')
ax.tick_params(axis='x', rotation=0)
plt.tight_layout()

result

---

## Ví dụ 3: Sửa lỗi code

**Câu hỏi:** "Code bị lỗi: KeyError: 'salary_from'"

**steps:**
1. Lỗi `KeyError: 'salary_from'` nghĩa là tên cột `salary_from` không tồn tại trong DataFrame. -> Nguyên nhân: tên cột sai.
2. Dữ liệu đã được đổi tên sang tiếng Việt -> cột lương bây giờ là `lương từ` và `lương đến`. -> Cần đổi tên cột trong code.
3. Sửa tất cả các tên cột tiếng Anh thành tên cột tiếng Việt tương ứng. -> Code sửa lại.

**explanation:**
Lỗi xảy ra do tên cột đã được đổi sang tiếng Việt trong bộ dữ liệu. Cụ thể:

- `salary_from` -> `lương từ`
- `salary_to` -> `lương đến`

Code đã được sửa, thay thế tên cột tiếng Anh bằng tên cột tiếng Việt. Code này lọc bảng `df` chỉ giữ các dòng có cột `lương từ` khác null, tạo cột `lương trung bình`, và sắp xếp giảm dần lấy top 10.

**code:**
# Lọc các tin có thông tin lương (cột đã đổi tên sang tiếng Việt)
df_salary = df[df['lương từ'].notna()].copy()

# Tính lương trung bình từ 2 cột lương từ và lương đến
df_salary['lương trung bình'] = (df_salary['lương từ'] + df_salary['lương đến']) / 2

# Sắp xếp giảm dần theo lương và lấy top 10 công việc lương cao nhất
result = df_salary[['tên công việc', 'tên công ty', 'lương trung bình']].sort_values('lương trung bình', ascending=False).head(10)
result

---

## Ví dụ 4: Câu hỏi gợi ý - KHÔNG cần code

**Câu hỏi:** "Tôi có thể phân tích gì từ dữ liệu này?"

**steps:**
1. Đây là câu hỏi gợi ý, không yêu cầu phân tích cụ thể. -> Không cần code.
2. Cần liệt kê các hướng phân tích khả thi dựa vào 6 DataFrame có sẵn. -> Trả lời bằng ngôn ngữ tự nhiên.

**explanation:**
Bộ dữ liệu CareerViet có rất nhiều chiều dữ liệu để phân tích. Dưới đây là một số gợi ý:

**Phân tích tổng quan:**
- Có bao nhiêu tin tuyển dụng? Phân bố lương như thế nào?
- Mức kinh nghiệm yêu cầu trung bình là bao nhiêu năm?

**Phân tích theo địa điểm:**
- Top 10 tỉnh/thành phố có nhiều tin tuyển dụng nhất?
- So sánh lương trung bình giữa các thành phố lớn?

**Phân tích theo ngành nghề:**
- Ngành nào đang tuyển dụng nhiều nhất?
- Ngành nào có mức lương cao nhất?

**Phân tích phúc lợi:**
- Phúc lợi nào được nhà tuyển dụng đưa ra nhiều nhất?

**Phân tích xu hướng:**
- Xu hướng tuyển dụng theo thời gian trong tháng gần nhất?

Bạn muốn phân tích theo hướng nào? Hãy cho tôi biết và tôi sẽ viết code phân tích chi tiết!

**code:** null

---

## Ví dụ 5: Mô tả dữ liệu - KHÔNG cần code

**Câu hỏi:** "Dữ liệu này có những cột gì?"

**steps:**
1. Đây là câu hỏi về cấu trúc dữ liệu, không cần phân tích. -> Không cần code.
2. Trả lời bằng ngôn ngữ tự nhiên, liệt kê các cột và ý nghĩa. -> Dựa vào schema đã cung cấp.

**explanation:**
Bộ dữ liệu CareerViet gồm **6 DataFrame** đã được nạp sẵn:

**1. `df` - Bảng chính** (~17,000 dòng): Chứa thông tin tổng quan mỗi tin tuyển dụng:
- `tên công việc`, `tên công ty`, `địa điểm chi tiết`
- `lương từ`, `lương đến` (VNĐ, ~30% tin có thông tin lương)
- `kinh nghiệm từ (năm)`, `kinh nghiệm đến (năm)`
- `hạn nộp`, `ngày cập nhật`

**2. `df_dia_diem`** - Bảng exploded theo địa điểm: mỗi dòng = 1 tin x 1 địa điểm.

**3. `df_nganh`** - Bảng exploded theo ngành nghề: mỗi dòng = 1 tin x 1 ngành.

**4. `df_phuc_loi`** - Bảng exploded theo phúc lợi: mỗi dòng = 1 tin x 1 phúc lợi.

**5. `df_dia_diem_nganh`** - Bảng kết hợp: mỗi dòng = 1 tin x 1 địa điểm x 1 ngành.

**6. `df_industries`** - Bảng mapping mã ngành sang tên ngành.

Bạn muốn tìm hiểu chi tiết về bảng nào?

**code:** null
