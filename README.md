# 🤖 Telegram QR Bot

Bot Telegram đơn giản để tạo và quản lý QR code.

---

## 🚀 Tính năng

* ✅ Tạo QR từ text / link
* 📂 Lưu QR vào database (SQLite)
* 👀 Xem lại QR đã tạo
* ✏️ Đổi tên QR
* 🗑 Xoá QR
* 🚫 Chặn trùng tên

---

## 🧱 Yêu cầu

* Python 3.11
* Telegram Bot Token (lấy từ @BotFather)

---

## ⚙️ Cài đặt

### 1. Clone repo

```bash
git clone <repo_url>
cd <project_folder>
```

---

### 2. Tạo môi trường ảo (khuyên dùng)

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

---

### 3. Cài thư viện

```bash
pip install -r requirements.txt
```

---

### 4. Tạo file `.env`

```env
TELEGRAM_BOT_TOKEN=your_token_here
```

---

### 5. Chạy bot

```bash
python main.py
```
hoặc

```bash
docker build -t qr_bot .
```
---

## 🧠 Cách sử dụng

1. Gõ `/start`
2. Chọn:

   * **Create QR** → nhập nội dung → lưu
   * **View QR** → xem / rename / delete

---

## 📁 Cấu trúc project

```
services/
├── qr_code.py      # flow tạo QR
├── view_qr.py      # xem / rename / delete
├── qr_db.py        # database SQLite
├── create_qr.py    # flow tạo QR
└── menu_markup.py  # markup menu

main.py      # entry point
telegram_ui_handlers.py  # bot handler
```

---

## 🗄 Database

* Sử dụng SQLite (`qr.db`)
* Bảng: `qr_codes`

---
