from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import os, time, re ,cv2
from werkzeug.utils import secure_filename
import pyodbc
from paddleocr import PaddleOCR
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "super-secret-key"

ALLOWED_EXTS = {"png", "jpg", "jpeg"}
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

server = r'DESKTOP-6TH2AKN\NGUYENANH'
database = 'Jobs'
username = 'sa'
password = 'YourPassword123'
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    f'SERVER={server};DATABASE={database};UID={username};PWD={password}'
)
cursor = conn.cursor()

ocr = PaddleOCR(use_textline_orientation=True, lang='vi')

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTS

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Vui lòng đăng nhập để sử dụng tính năng này.")
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated_function

# Hàm xử lý OCR và trích xuất thông tin
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    return thresh

def extract_info_from_cv(image_path):
    preprocessed = preprocess_image(image_path)
    cv2.imwrite("tmp_preprocessed.png", preprocessed)

    ocr_results = ocr.predict("tmp_preprocessed.png")
    lines = [line[1][0] for page in ocr_results for line in page]
    # loại ký tự lẻ
    lines = [re.sub(r'[^A-Za-z0-9@.,\sÀ-ỹ-]', '', l) for l in lines if l.strip()]
    full_text = "\n".join(lines)

    info = {
        "HoTen": None,
        "Email": None,
        "SoDienThoai": None,
        "DiaChi": None,
        "KyNang": [],
        "HocVan": None,
        "KinhNghiem": None,
        "ViTriMongMuon": None
    }

    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", full_text, re.IGNORECASE)
    if email_match:
        info["Email"] = email_match.group(0).strip()

    phone_match = re.search(r"(\+?\d{1,3}[\s.-]?)?(\(?\d{3}\)?[\s.-]?)?[\d\s.-]{7,15}", full_text)
    if phone_match:
        info["SoDienThoai"] = phone_match.group(0).strip().replace(" ", "")

    for line in lines[:20]:
        if not info["HoTen"] and not re.search(r"[\d@:]", line):
            name_match = re.search(r"^([A-Z][a-z]+(?:\s[A-Z][a-z]+){1,})", line)
            if name_match:
                info["HoTen"] = name_match.group(1)
                break

    sections = re.split(r"(Kinh Nghiệm|Học Vấn|Kỹ Năng|Skills|Education|Experience):", full_text, flags=re.IGNORECASE)
    current_section = None
    for item in sections:
        item = item.strip()
        if not item:
            continue
        if re.search(r"Kinh Nghiệm|Experience", item, re.IGNORECASE):
            current_section = "KinhNghiem"
        elif re.search(r"Học Vấn|Education", item, re.IGNORECASE):
            current_section = "HocVan"
        elif re.search(r"Kỹ Năng|Skills", item, re.IGNORECASE):
            current_section = "KyNang"
        else:
            if current_section == "KinhNghiem" and not info["KinhNghiem"]:
                info["KinhNghiem"] = item.strip()
            elif current_section == "HocVan" and not info["HocVan"]:
                info["HocVan"] = item.strip()
            elif current_section == "KyNang":
                skills = [skill.strip() for skill in item.split("\n") if skill.strip()]
                info["KyNang"].extend(skills)

    info["KyNang"] = list(set([k for k in info["KyNang"] if len(k.split()) > 1]))
    return info, full_text

# lưu thông tin ứng viên 
def save_candidate_to_db(cv_info, user_id=None):
    if user_id is None:
        if not cv_info.get("Email"):
            cv_info["Email"] = f"user{int(time.time())}@example.com"
        if not cv_info.get("HoTen"):
            cv_info["HoTen"] = "none"
        cursor.execute("""
            INSERT INTO NguoiDung (HoTen, Email, MatKhau, VaiTro)
            OUTPUT INSERTED.MaNguoiDung
            VALUES (?, ?, ?, ?)
        """, (cv_info["HoTen"], cv_info["Email"], "123456", "UngVien"))
        user_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO UngVien (MaNguoiDung, SoDienThoai, DiaChi, HocVan, KinhNghiem, KyNang, ViTriMongMuon, DuongDanCV)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        cv_info.get("SoDienThoai"),
        cv_info.get("DiaChi"),
        cv_info.get("HocVan"),
        cv_info.get("KinhNghiem"),
        ", ".join(cv_info.get("KyNang") or []),
        cv_info.get("ViTriMongMuon"),
        cv_info.get("DuongDanCV")
    ))
    conn.commit()
    return user_id


def get_job_suggestions(cv_info):
    suggestions = []
    cursor.execute("SELECT MaViecLam, TenViecLam, KyNang FROM ViecLam")
    jobs = cursor.fetchall()
    candidate = set(skill.strip().lower() for skill in (cv_info.get("KyNang") or []))
    for job in jobs:
        job_id, job_name, required_skills = job
        if not required_skills: continue
        required = set(s.strip().lower() for s in required_skills.split(","))
        match = len(required & candidate) / len(required) * 100 if required else 0
        suggestions.append({
            "Job": job_name,
            "Match": round(match, 1),
            "MatchedSkills": ", ".join(sorted(required & candidate)) if (required & candidate) else "Không có"
        })
    suggestions.sort(key=lambda x: x["Match"], reverse=True)
    return suggestions

@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    Email = request.form.get("Email")
    MatKhau = request.form.get("MatKhau")

    cursor.execute("SELECT MaNguoiDung, HoTen, MatKhau FROM NguoiDung WHERE Email=? AND VaiTro='UngVien'", (Email,))
    row = cursor.fetchone()

    if row and check_password_hash(row.MatKhau, MatKhau):
        session["user_id"] = row.MaNguoiDung
        session["user_name"] = row.HoTen
        flash(f"Chào mừng {row.HoTen}!")
        return redirect(url_for("home"))  
    else:
        flash("Email hoặc mật khẩu không đúng!")
        return redirect(url_for("login_page"))

@app.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")

@app.route("/register", methods=["POST"])
def register():
    HoTen = request.form.get("HoTen")
    Email = request.form.get("Email")
    MatKhau = request.form.get("MatKhau")

    if not HoTen or not Email or not MatKhau:
        flash("Vui lòng điền đầy đủ thông tin!")
        return redirect(url_for("register_page"))

    hashed_pw = generate_password_hash(MatKhau)

    try:
        cursor.execute("""
            INSERT INTO NguoiDung (HoTen, Email, MatKhau, VaiTro)
            OUTPUT INSERTED.MaNguoiDung
            VALUES (?, ?, ?, 'UngVien')
        """, (HoTen, Email, hashed_pw))
        ma_nguoi_dung = cursor.fetchone()[0]
        conn.commit()

        session["user_id"] = ma_nguoi_dung
        session["user_name"] = HoTen
        flash(f"Đăng ký thành công! Chào mừng {HoTen}!")
        return redirect(url_for("home"))

    except pyodbc.IntegrityError:
        flash("Email đã tồn tại!")
        return redirect(url_for("register_page"))

@app.route("/", methods=["GET"])
@login_required
def home():
    return render_template("index.html")


@app.route("/upload_ajax", methods=["POST"])
def upload_ajax():
    try:
        if "cvfile" not in request.files:
            return jsonify({"error": "Không tìm thấy file tải lên"}), 400

        file = request.files["cvfile"]
        if file.filename.strip() == "":
            return jsonify({"error": "Chưa chọn file"}), 400
        if not allowed_file(file.filename):
            return jsonify({"error": "Chỉ nhận ảnh JPG, JPEG, PNG"}), 400

        # Lưu file
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)
        print(f"[INFO] File saved to: {save_path}")

        # OCR và trích xuất thông tin
        cv_info, full_text = extract_info_from_cv(save_path)
        cv_info["DuongDanCV"] = save_path.replace("\\", "/")
        print("[INFO] CV Info Extracted:", cv_info)
        print("[INFO] Full Text Extracted:", full_text)

        user_id = save_candidate_to_db(cv_info)
        session["user_id"] = user_id
        session["user_name"] = cv_info.get("HoTen") or "Ứng viên"

        suggestions = get_job_suggestions(cv_info)
        session["cv_info"] = cv_info
        session["suggestions"] = suggestions
        print("[INFO] Job Suggestions:", suggestions)

        return jsonify({
            "success": True,
            "full_text": full_text,
            "cv_info": cv_info,
            "suggestions": suggestions,
            "file_path": save_path.replace("\\", "/")
        })

    except Exception as e:
        import traceback
        print("[ERROR] Exception during OCR processing:")
        traceback.print_exc()
        return jsonify({"error": f"Lỗi xử lý: {str(e)}"}), 500

@app.route("/result")
@login_required
def show_result():
    cv_info = session.get("cv_info")
    suggestions = session.get("suggestions")
    if not cv_info or not suggestions:
        flash("Chưa có dữ liệu để hiển thị!")
        return redirect(url_for("home"))
    return render_template("result.html", info=cv_info, jobs=suggestions)

@app.route("/logout")
def logout():
    session.clear()
    flash("Bạn đã đăng xuất.")
    return redirect(url_for("login_page"))

@app.route("/admin/login", methods=["GET"])
def admin_login_page():
    return render_template("admin_login.html")

@app.route("/admin/login", methods=["POST"])
def admin_login():
    Email = request.form.get("Email")
    MatKhau = request.form.get("MatKhau")

    cursor.execute("SELECT MaNguoiDung, HoTen, MatKhau FROM NguoiDung WHERE Email=? AND VaiTro='QuanTri'", (Email,))
    row = cursor.fetchone()

    if row and check_password_hash(row.MatKhau, MatKhau):
        session.pop("user_id", None)
        session.pop("user_name", None)
        session.pop("admin_id", None)
        session.pop("admin_name", None)

        session["admin_id"] = row.MaNguoiDung
        session["admin_name"] = row.HoTen
        flash(f"Chào mừng Admin {row.HoTen}!")
        return redirect(url_for("admin_home"))
    else:
        flash("Email hoặc mật khẩu không đúng!")
        return redirect(url_for("admin_login_page"))

@app.route("/admin/register", methods=["GET"])
def admin_register_page():
    return render_template("admin_register.html")

@app.route("/admin/register", methods=["POST"])
def admin_register():
    HoTen = request.form.get("HoTen")
    Email = request.form.get("Email")
    MatKhau = request.form.get("MatKhau")

    if not HoTen or not Email or not MatKhau:
        flash("Vui lòng điền đầy đủ thông tin!")
        return redirect(url_for("admin_register_page"))

    cursor.execute("SELECT 1 FROM NguoiDung WHERE Email=?", (Email,))
    if cursor.fetchone():
        flash("Email đã tồn tại! Vui lòng dùng email khác.")
        return redirect(url_for("admin_register_page"))

    hashed_pw = generate_password_hash(MatKhau)
    cursor.execute("""
        INSERT INTO NguoiDung (HoTen, Email, MatKhau, VaiTro)
        OUTPUT INSERTED.MaNguoiDung
        VALUES (?, ?, ?, 'QuanTri')
    """, (HoTen, Email, hashed_pw))
    ma_nguoi_dung = cursor.fetchone()[0]
    conn.commit()
    session.pop("user_id", None)
    session.pop("user_name", None)

    session["admin_id"] = ma_nguoi_dung
    session["admin_name"] = HoTen
    flash(f"Đăng ký Admin thành công! Chào mừng {HoTen}!")

    return redirect(url_for("admin_home"))

def admin_login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "admin_id" not in session:
            flash("Vui lòng đăng nhập Admin để sử dụng tính năng này.")
            return redirect(url_for("admin_login_page"))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/admin")
@admin_login_required
def admin_home():
    admin_name = session.get("admin_name", "Admin")

    cursor.execute("""
        SELECT u.MaNguoiDung, u.HoTen, u.Email, uv.SoDienThoai, uv.KyNang, uv.DuongDanCV
        FROM NguoiDung u
        LEFT JOIN UngVien uv ON u.MaNguoiDung = uv.MaNguoiDung
        WHERE u.VaiTro='UngVien'
        ORDER BY u.MaNguoiDung DESC
    """)
    candidates = cursor.fetchall()

    return render_template("admin_home.html", admin_name=admin_name, candidates=candidates)

@app.route("/admin/dashboard")
@admin_login_required
def admin_dashboard():
    return redirect(url_for("admin_home"))

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    flash("Admin đã đăng xuất.")
    return redirect(url_for("admin_login_page"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
