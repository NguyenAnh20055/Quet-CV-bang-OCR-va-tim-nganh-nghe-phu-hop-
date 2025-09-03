# Quét CV bằng OCR và Tìm Ngành Nghề Phù Hợp

## 1. Giới thiệu
Đây là một ứng dụng web được xây dựng bằng Flask (Python) nhằm hỗ trợ:  
- Người dùng (ứng viên) có thể tải lên CV (hồ sơ xin việc) dạng ảnh.  
- Hệ thống sử dụng OCR (Optical Character Recognition) với thư viện PaddleOCR để trích xuất văn bản từ CV.  
- Sau khi trích xuất thông tin, hệ thống sẽ phân tích học vấn, kinh nghiệm, kỹ năng của ứng viên.  
- Đối chiếu với cơ sở dữ liệu việc làm để gợi ý ngành nghề phù hợp nhất.  
- Quản trị viên (Admin) có thể quản lý danh sách ứng viên và CV đã nộp.  

Ứng dụng này có thể được mở rộng thành một hệ thống tuyển dụng thông minh, tự động đề xuất công việc cho ứng viên dựa trên kỹ năng và kinh nghiệm.  

---

## 2. Cấu trúc dự án
```
BTLCDS/
│──  uploads/             # CV mà ứng viên tải lên
│
│── templates/               # Giao diện HTML
│   │── admin_home.html      # Trang quản trị, xem danh sách ứng viên
│   │── admin_login.html     # Đăng nhập Admin
│   │── admin_register.html  # Đăng ký Admin
│   │── index.html           # Trang chủ ứng viên
│   │── login.html           # Đăng nhập ứng viên
│   │── register.html        # Đăng ký ứng viên
│   │── result.html          # Hiển thị kết quả OCR & gợi ý ngành nghề
│
│── app.py                   # File chính chạy Flask App
│── cv4.png                  # CV mẫu để test OCR
│── QuetOCR.sql              # File SQL khởi tạo cơ sở dữ liệu
```

---

## 3. Cài đặt

### 3.1. Yêu cầu môi trường
- Python 3.8+  
- pip  
- SQL Server  
- Trình duyệt web bất kỳ  

### 3.2. Cài đặt thư viện Python
Trong terminal, chạy:  
```bash
pip install flask paddleocr opencv-python pyodbc werkzeug
```
Lưu ý: Khi cài paddleocr lần đầu, nó sẽ tự động tải model OCR (khoảng vài trăm MB).  

### 3.3. Chuẩn bị cơ sở dữ liệu
- Import file `QuetOCR.sql` vào SQL Server.  
- File SQL sẽ tạo các bảng chính như:  
  - `NguoiDung` (lưu thông tin người dùng / admin)  
  - `UngVien` (lưu thông tin ứng viên và CV đã phân tích)  
  - `ViecLam` (danh sách công việc và kỹ năng yêu cầu)  
- Chỉnh sửa cấu hình kết nối trong `app.py`:  
```python
server = r'DESKTOP-6TH2AKN\NGUYENANH'
database = 'Jobs'
username = 'sa'
password = 'YourPassword123'
```

---

## 4. Chạy ứng dụng
Trong thư mục dự án, chạy:  
```bash
python app.py
```
Ứng dụng sẽ chạy tại địa chỉ: http://127.0.0.1:5000/  

---

## 5. Các tính năng chính

### 5.1. Ứng viên (User)
- Đăng ký / Đăng nhập tài khoản ứng viên.  
- Tải lên CV (file ảnh .png, .jpg, .jpeg).  
- Hệ thống OCR quét nội dung CV và trích xuất thông tin:  
  - Họ tên  
  - Email  
  - Số điện thoại  
  - Địa chỉ  
  - Kỹ năng  
  - Học vấn  
  - Kinh nghiệm  
  - Vị trí mong muốn  
- Lưu thông tin ứng viên và CV vào cơ sở dữ liệu.  
- Gợi ý công việc phù hợp với tỷ lệ khớp kỹ năng (%).  
- Hiển thị kết quả trên giao diện `result.html`.  

### 5.2. Quản trị viên (Admin)
- Đăng ký / Đăng nhập tài khoản Admin.  
- Truy cập trang quản trị `admin_home.html`.  
- Xem danh sách ứng viên đã nộp CV:  
  - Tên, Email, Số điện thoại, Kỹ năng, Đường dẫn CV.  
- Đăng xuất Admin.  

---

## 6. Chi tiết kỹ thuật
- **Flask**: Framework web chính.  
- **PaddleOCR**: OCR trích xuất văn bản từ ảnh CV (hỗ trợ tiếng Việt).  
- **OpenCV**: Tiền xử lý ảnh (chuyển xám, threshold để tăng độ chính xác OCR).  
- **PyODBC**: Kết nối SQL Server.  
- **Werkzeug Security**: Hash mật khẩu bằng `generate_password_hash`, kiểm tra bằng `check_password_hash`.  
- **Session + Flash**: Quản lý phiên đăng nhập và hiển thị thông báo.  
---

## 7. Quy trình hoạt động
1. Ứng viên đăng nhập và upload CV.  
2. Ảnh CV được tiền xử lý (grayscale + threshold).  
3. PaddleOCR đọc ảnh và trả về văn bản.  
4. Hệ thống phân tích văn bản -> trích xuất email, số điện thoại, kỹ năng, học vấn, kinh nghiệm.  
5. Lưu thông tin ứng viên vào CSDL.  
6. Đối chiếu kỹ năng của ứng viên với bảng `ViecLam`.  
7. Tính toán tỷ lệ khớp (%) và sắp xếp danh sách công việc gợi ý.  
8. Hiển thị cho ứng viên trên giao diện web.  
