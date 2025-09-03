CREATE DATABASE Jobs;
GO
USE Jobs;
GO
-- Bảng người dùng
CREATE TABLE NguoiDung (
    MaNguoiDung INT IDENTITY(1,1) PRIMARY KEY,
    HoTen NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100) UNIQUE NULL,
    MatKhau NVARCHAR(255) NOT NULL,
    VaiTro NVARCHAR(20) DEFAULT N'UngVien' CHECK (VaiTro IN (N'UngVien', N'QuanTri')),
    NgayTao DATETIME DEFAULT GETDATE(),
    NgayCapNhat DATETIME NULL
);
GO

-- Hồ sơ ứng viên
CREATE TABLE UngVien (
    MaUngVien INT IDENTITY(1,1) PRIMARY KEY,
    MaNguoiDung INT NULL,
    SoDienThoai NVARCHAR(20),
    DiaChi NVARCHAR(255),
    HocVan NVARCHAR(MAX),
    KinhNghiem NVARCHAR(MAX),
    KyNang NVARCHAR(MAX),
    ChungChi NVARCHAR(MAX),
    ViTriMongMuon NVARCHAR(100),
    DuongDanCV NVARCHAR(MAX),
    DuLieuJson NVARCHAR(MAX),
    NgayTao DATETIME DEFAULT GETDATE(),
    NgayCapNhat DATETIME NULL,
    FOREIGN KEY (MaNguoiDung) REFERENCES NguoiDung(MaNguoiDung) ON DELETE CASCADE
);
GO

-- Thông tin công ty


-- Bảng việc làm
CREATE TABLE ViecLam (
    MaViecLam INT PRIMARY KEY IDENTITY(1,1),
    TenViecLam NVARCHAR(255),
    KyNang NVARCHAR(MAX),
    TrinhDo NVARCHAR(100),
    KinhNghiem NVARCHAR(100),
    MaCongTy INT,
    FOREIGN KEY (MaCongTy) REFERENCES CongTy(MaCongTy)
);
GO

go
INSERT INTO ViecLam (TenViecLam, KyNang, TrinhDo, KinhNghiem)
VALUES
-- Backend / Python
(N'Python Developer (Fresher)', N'Python, Django/Flask, SQL, Git', N'Đại học CNTT hoặc tương đương', N'0 năm (Fresher)'),
(N'Python Developer (Junior)', N'Python, Django, REST API, SQL, Docker', N'Đại học trở lên', N'1-2 năm'),
(N'Python Developer (Senior)', N'Python, Django, FastAPI, Microservices, Cloud (AWS/Azure), SQL/NoSQL', N'Đại học trở lên', N'3-5 năm'),

-- Data Engineer
(N'Data Engineer (Junior)', N'SQL, ETL, Hadoop, Airflow, Python', N'Đại học trở lên', N'1-2 năm'),
(N'Data Engineer (Senior)', N'Big Data (Spark, Kafka), Data Warehouse (Snowflake/BigQuery), Cloud (AWS/GCP), Python/Scala', N'Đại học trở lên', N'3-5 năm'),

-- AI / Machine Learning
(N'AI Engineer (Fresher)', N'Machine Learning cơ bản, Python, Scikit-learn, Jupyter Notebook', N'Đại học CNTT hoặc tương đương', N'0 năm (Fresher)'),
(N'AI Engineer (Junior)', N'Machine Learning, Deep Learning, TensorFlow/PyTorch, Python, SQL', N'Đại học trở lên', N'1-2 năm'),
(N'AI Engineer (Senior)', N'ML/DL, MLOps, Cloud AI Services, LLM, NLP/CV, Python, Kubernetes', N'Thạc sĩ/Đại học trở lên', N'3-5 năm'),

-- Data Annotation / Data Labelling
(N'Data Annotation Specialist', N'Gán nhãn dữ liệu, Labelbox, CVAT, Hiểu biết AI/ML', N'Cao đẳng trở lên', N'0-1 năm'),
(N'Data Labelling Executive', N'Labelbox, CVAT, Kiểm tra chất lượng dữ liệu, Annotation Tool', N'Cao đẳng/Đại học', N'1-2 năm'),
(N'AI Data Assistant', N'Xử lý dữ liệu, Gán nhãn hình ảnh, Labelbox, AI/ML cơ bản', N'Cao đẳng trở lên', N'0-1 năm'),
(N'Computer Vision Intern', N'Annotation hình ảnh, Hiểu biết cơ bản AI/ML, OpenCV', N'Sinh viên năm cuối/Đại học', N'Thực tập'),

-- Frontend Developer
(N'Frontend Developer (Fresher)', N'HTML, CSS, JavaScript, React hoặc Vue', N'Cao đẳng trở lên', N'0 năm (Fresher)'),
(N'Frontend Developer (Junior)', N'HTML, CSS, JavaScript, React/Vue/Angular, Git', N'Cao đẳng/Đại học', N'1-2 năm'),
(N'Frontend Developer (Senior)', N'JavaScript, React, Vue, Angular, TypeScript, Webpack, Performance Optimization', N'Đại học trở lên', N'3-5 năm'),

-- Cybersecurity
(N'Cybersecurity Specialist (Junior)', N'Network Security, Firewall, Linux, SIEM, Vulnerability Assessment', N'Đại học trở lên', N'1-2 năm'),
(N'Cybersecurity Specialist (Senior)', N'Penetration Testing, Threat Hunting, Cloud Security, Incident Response, Python/Bash', N'Đại học trở lên (ưu tiên chứng chỉ CEH/CISSP)', N'3-5 năm');
GO








