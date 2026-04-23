FROM python:3.11

# Tạo thư mục làm việc trong container
WORKDIR /app

# Copy file danh sách thư viện vào trước
COPY requirements.txt .

# Cài đặt thư viện
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ code vào container
COPY . .

# Lệnh để chạy bot
CMD ["python", "main.py"]