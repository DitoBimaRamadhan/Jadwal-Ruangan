# 📚 PANDUAN PENGGUNAAN SISTEM JADWAL & RUANGAN

> **Sistem Manajemen Penjadwalan Kuliah dengan Deteksi Otomatis Bentrok Jadwal**

---

## 📖 DAFTAR ISI

1. [Pendahuluan](#pendahuluan)
2. [Prasyarat & Instalasi](#prasyarat--instalasi)
3. [Quick Start (5 Menit)](#quick-start-5-menit)
4. [Menjalankan Sistem](#menjalankan-sistem)
5. [Penggunaan Dashboard](#penggunaan-dashboard)
6. [Penggunaan API](#penggunaan-api)
7. [Contoh Kasus Penggunaan](#contoh-kasus-penggunaan)
8. [Troubleshooting](#troubleshooting)
9. [FAQ](#faq)

---

## 🎯 Pendahuluan

Sistem Jadwal & Ruangan adalah aplikasi manajemen penjadwalan kuliah yang cerdas dengan fitur:

✅ **Deteksi Otomatis Bentrok Jadwal** (3D Conflict Detection):
- Bentrok Ruangan: Satu ruangan digunakan dua kelas bersamaan
- Bentrok Dosen: Satu dosen mengajar dua kelas bersamaan
- Melebihi Kapasitas: Jumlah mahasiswa > kapasitas ruangan

✅ **Notifikasi Real-time** menggunakan Observer Pattern
- Notifikasi untuk Mahasiswa
- Notifikasi untuk Dosen
- Notifikasi untuk Admin Akademik

✅ **Interface Dual**:
- **REST API** (Backend) untuk programmatic access
- **Web Dashboard** (Frontend) untuk interface yang user-friendly

---

## 💻 Prasyarat & Instalasi

### Prasyarat Sistem

Sebelum memulai, pastikan sudah terinstall:

- **Python 3.8+** ([Download](https://www.python.org/))
- **pip** (package manager Python - biasanya sudah terinstall dengan Python)
- **Git** (optional, untuk clone repository)

### Verifikasi Instalasi

```powershell
# Buka PowerShell atau Command Prompt
python --version
pip --version
```

### Instalasi Dependensi

#### Langkah 1: Buka Terminal di Folder Project

```powershell
# Windows PowerShell
cd "d:\KULIAH\Semester 3\Pemrograman Berorientasi Objek untuk Sistem AI Agenik\Tugas\Jadwal & Ruangan"
```

#### Langkah 2: Buat Virtual Environment (Recommended)

```powershell
# Buat virtual environment
python -m venv .venv

# Aktifkan virtual environment
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# Jika error "cannot be loaded because running scripts is disabled", jalankan:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Kemudian coba lagi: .\.venv\Scripts\Activate.ps1
```

Setelah berhasil, akan ada `(.venv)` di awal command prompt.

#### Langkah 3: Install Dependencies

```powershell
# Pastikan virtual environment sudah aktif (ada (.venv) di depan)
pip install -r requirements.txt
```

**Dependencies yang akan diinstall:**
- `pydantic==2.5.0` - Data validation
- `flask==3.0.0` - Web framework untuk API
- `flask-cors==4.0.0` - CORS support
- `requests==2.31.0` - HTTP library untuk test

---

## 🚀 Quick Start (5 Menit)

### Cara Tercepat Menjalankan Sistem

#### 1. Buka Terminal & Aktifkan Virtual Environment

```powershell
cd "d:\KULIAH\Semester 3\Pemrograman Berorientasi Objek untuk Sistem AI Agenik\Tugas\Jadwal & Ruangan"
.\.venv\Scripts\Activate.ps1
```

#### 2. Jalankan API Server

```powershell
python api.py
```

**Jika sukses, akan melihat:**
```
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

#### 3. Buka Terminal Baru (Di VS Code: Ctrl+Shift+`)

```powershell
# Di terminal baru, aktifkan virtual environment lagi
.\.venv\Scripts\Activate.ps1

# Jalankan Web Dashboard
python web_dashboard.py
```

**Jika sukses, akan melihat:**
```
 * Running on http://127.0.0.1:5001
Press CTRL+C to quit
```

#### 4. Buka Browser Web

Buka tab browser baru dan akses:

- **Dashboard**: [http://localhost:5001](http://localhost:5001)
- **API Documentation**: [http://localhost:5000/api](http://localhost:5000/api)

#### 5. Mulai Gunakan!

Sekarang Anda bisa:
- ✅ Menambah jadwal kuliah baru
- ✅ Melihat daftar jadwal
- ✅ Menghapus jadwal
- ✅ Melihat notifikasi bentrok jadwal
- ✅ Export data jadwal

---

## 📋 Menjalankan Sistem

### Struktur File Project

```
Jadwal & Ruangan/
├── schedule_system.py      # Core logic sistem penjadwalan
├── api.py                  # REST API server (port 5000)
├── web_dashboard.py        # Web dashboard (port 5001)
├── test_schedule_system.py # Unit tests
├── requirements.txt        # Python dependencies
├── .venv/                  # Virtual environment (dibuat otomatis)
└── README.md              # Dokumentasi lengkap
```

### Menjalankan Setiap Komponen

#### A. Core Schedule System

File `schedule_system.py` adalah jantung sistem. Berisi:
- Model data (Schedule, Room, TimeSlot, dll)
- Engine deteksi konflik
- Observer pattern untuk notifikasi
- Suggestion engine

**Tidak perlu menjalankan file ini secara terpisah** - sudah diimport oleh API dan Dashboard.

#### B. REST API Server

```powershell
# Aktifkan virtual environment terlebih dahulu
.\.venv\Scripts\Activate.ps1

# Jalankan API
python api.py
```

**Informasi:**
- **Port:** 5000
- **URL Base:** `http://localhost:5000`
- **API Endpoint:** `http://localhost:5000/api`

#### C. Web Dashboard

```powershell
# Aktifkan virtual environment
.\.venv\Scripts\Activate.ps1

# Jalankan dashboard
python web_dashboard.py
```

**Informasi:**
- **Port:** 5001
- **URL:** `http://localhost:5001`
- **Fitur:** Interface user-friendly untuk manajemen jadwal

#### D. Menjalankan Tests

```powershell
# Aktifkan virtual environment
.\.venv\Scripts\Activate.ps1

# Jalankan semua tests
python -m pytest test_schedule_system.py -v

# Atau jalankan file test secara langsung
python test_schedule_system.py
```

### Mode Pengembangan vs Production

#### Development Mode
```powershell
# Dengan debug output lengkap
python api.py
python web_dashboard.py
```

#### Production Mode (Optional)
Untuk production, gunakan WSGI server seperti Gunicorn:
```powershell
pip install gunicorn
gunicorn -w 4 api:app --bind 0.0.0.0:5000
```

---

## 🎨 Penggunaan Dashboard

### Akses Dashboard

1. **Buka Browser:** `http://localhost:5001`
2. **Tampilan Utama:** Daftar jadwal dalam format tabel

### Fitur-Fitur Dashboard

#### 1. **Melihat Daftar Jadwal**
- Menampilkan semua jadwal yang sudah dibuat
- Info: Kode Kursus, Nama Dosen, Ruangan, Waktu, Jumlah Mahasiswa

#### 2. **Menambah Jadwal Baru**
```
Form Input:
- Kode Kursus (Course Code)
- Nama Kursus (Course Name)
- Nama Dosen (Lecturer Name)
- Hari (Day) - Dropdown: Monday-Sunday
- Jam Mulai (Start Time) - Format: HH:MM
- Jam Selesai (End Time) - Format: HH:MM
- Ruangan (Room) - Pilih dari daftar
- Jumlah Mahasiswa (Number of Students)
```

#### 3. **Menghapus Jadwal**
- Klik tombol "Hapus" pada jadwal yang ingin dihapus
- Akan muncul konfirmasi

#### 4. **Melihat Notifikasi**
- Dashboard menampilkan peringatan jika ada konflik jadwal:
  - ⚠️ Bentrok Ruangan
  - ⚠️ Bentrok Dosen
  - ⚠️ Melebihi Kapasitas Ruangan

#### 5. **Statistik & Ringkasan**
- Total jadwal
- Total ruangan
- Jadwal per hari
- Jadwal per dosen

### Contoh Penggunaan Dashboard

**Skenario: Menambah Jadwal Baru**

1. Klik tombol "Tambah Jadwal Baru"
2. Isi form:
   - Course Code: `MATHS101`
   - Course Name: `Calculus I`
   - Lecturer: `Dr. Budi Santoso`
   - Day: `MONDAY`
   - Start Time: `08:00`
   - End Time: `10:00`
   - Room: `A101`
   - Students: `25`
3. Klik "Simpan"
4. Jadwal akan ditambahkan & notifikasi akan muncul jika ada konflik

---

## 🔌 Penggunaan API

### Endpoint Utama

#### 1. **GET /api/schedules**
Ambil semua jadwal

```bash
curl -X GET http://localhost:5000/api/schedules
```

**Response:**
```json
{
  "status": "success",
  "message": "Schedules retrieved successfully",
  "data": [
    {
      "schedule_id": "SCH001",
      "course_name": "Calculus I",
      "course_code": "MATHS101",
      "lecturer_name": "Dr. Budi Santoso",
      "day": "MONDAY",
      "start_time": "08:00",
      "end_time": "10:00",
      "room_name": "A101",
      "capacity": 40,
      "num_students": 25,
      "created_at": "2024-01-22T10:30:00"
    }
  ]
}
```

#### 2. **POST /api/schedules**
Tambah jadwal baru

```bash
curl -X POST http://localhost:5000/api/schedules \
  -H "Content-Type: application/json" \
  -d '{
    "course_code": "PHYS101",
    "course_name": "Physics I",
    "lecturer_name": "Dr. Ahmad Hasan",
    "day": "TUESDAY",
    "start_time": "10:00",
    "end_time": "12:00",
    "room_id": "A102",
    "num_students": 30
  }'
```

**Response:**
```json
{
  "status": "success",
  "message": "Schedule created successfully",
  "data": {
    "schedule_id": "SCH002",
    "course_name": "Physics I",
    ...
  }
}
```

#### 3. **GET /api/schedules/{schedule_id}**
Ambil jadwal spesifik

```bash
curl -X GET http://localhost:5000/api/schedules/SCH001
```

#### 4. **DELETE /api/schedules/{schedule_id}**
Hapus jadwal

```bash
curl -X DELETE http://localhost:5000/api/schedules/SCH001
```

#### 5. **GET /api/conflicts**
Ambil semua konflik jadwal

```bash
curl -X GET http://localhost:5000/api/conflicts
```

**Response:**
```json
{
  "status": "success",
  "data": [
    {
      "conflict_id": "CONF001",
      "conflict_type": "room_conflict",
      "description": "Room A101 double-booked on MONDAY 08:00-10:00",
      "schedules_involved": ["SCH001", "SCH002"]
    }
  ]
}
```

#### 6. **GET /api/rooms**
Ambil daftar ruangan

```bash
curl -X GET http://localhost:5000/api/rooms
```

#### 7. **GET /api/notifications**
Ambil notifikasi

```bash
curl -X GET http://localhost:5000/api/notifications
```

### Menggunakan API dengan Python

```python
import requests
import json

API_URL = "http://localhost:5000/api"

# 1. Get all schedules
response = requests.get(f"{API_URL}/schedules")
schedules = response.json()
print(json.dumps(schedules, indent=2))

# 2. Create new schedule
new_schedule = {
    "course_code": "ENG101",
    "course_name": "English Literature",
    "lecturer_name": "Dr. Siti Nurhaliza",
    "day": "WEDNESDAY",
    "start_time": "13:00",
    "end_time": "15:00",
    "room_id": "B201",
    "num_students": 35
}

response = requests.post(
    f"{API_URL}/schedules",
    json=new_schedule,
    headers={"Content-Type": "application/json"}
)
print(response.json())

# 3. Get conflicts
response = requests.get(f"{API_URL}/conflicts")
conflicts = response.json()
print(json.dumps(conflicts, indent=2))

# 4. Delete schedule
response = requests.delete(f"{API_URL}/schedules/SCH001")
print(response.json())
```

### Menggunakan API dengan JavaScript/Fetch

```javascript
const API_URL = "http://localhost:5000/api";

// 1. Get all schedules
async function getSchedules() {
  const response = await fetch(`${API_URL}/schedules`);
  const data = await response.json();
  console.log(data);
}

// 2. Create new schedule
async function createSchedule() {
  const newSchedule = {
    course_code: "CHEM101",
    course_name: "Chemistry Basics",
    lecturer_name: "Dr. Rini Wijaya",
    day: "THURSDAY",
    start_time: "09:00",
    end_time: "11:00",
    room_id: "C301",
    num_students: 28
  };

  const response = await fetch(`${API_URL}/schedules`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(newSchedule)
  });
  
  const data = await response.json();
  console.log(data);
}

// 3. Get conflicts
async function getConflicts() {
  const response = await fetch(`${API_URL}/conflicts`);
  const data = await response.json();
  console.log(data);
}
```

---

## 📚 Contoh Kasus Penggunaan

### Kasus 1: Membuat Jadwal Kuliah Baru

**Skenario:** Admin akademik ingin menambah jadwal untuk kursus Matematika.

**Langkah:**

1. **Via Dashboard:**
   - Buka http://localhost:5001
   - Klik "Tambah Jadwal"
   - Isi form dengan data:
     - Course Code: `MATH101`
     - Course Name: `Matematika Dasar`
     - Lecturer: `Prof. Dr. Bambang`
     - Day: `MONDAY`
     - Time: `08:00` - `10:00`
     - Room: `A101`
     - Students: `40`

2. **Via API (cURL):**
```bash
curl -X POST http://localhost:5000/api/schedules \
  -H "Content-Type: application/json" \
  -d '{
    "course_code": "MATH101",
    "course_name": "Matematika Dasar",
    "lecturer_name": "Prof. Dr. Bambang",
    "day": "MONDAY",
    "start_time": "08:00",
    "end_time": "10:00",
    "room_id": "A101",
    "num_students": 40
  }'
```

3. **Via Python:**
```python
import requests

response = requests.post(
    "http://localhost:5000/api/schedules",
    json={
        "course_code": "MATH101",
        "course_name": "Matematika Dasar",
        "lecturer_name": "Prof. Dr. Bambang",
        "day": "MONDAY",
        "start_time": "08:00",
        "end_time": "10:00",
        "room_id": "A101",
        "num_students": 40
    }
)
print(response.json())
```

### Kasus 2: Deteksi Bentrok Jadwal

**Skenario:** Sistem mendeteksi dua jadwal menggunakan ruangan yang sama pada waktu bersamaan.

**Event yang Terjadi:**
1. Admin menambah jadwal pertama: Senin 08:00-10:00 di ruangan A101
2. Admin menambah jadwal kedua: Senin 09:00-11:00 di ruangan A101 (BENTROK!)
3. Sistem mendeteksi konflik dan mengirim notifikasi

**Output Sistem:**
```json
{
  "conflict_type": "room_conflict",
  "message": "Room A101 is double-booked on MONDAY 08:00-11:00",
  "affected_schedules": [
    {
      "schedule_id": "SCH001",
      "course_name": "Matematika Dasar"
    },
    {
      "schedule_id": "SCH002",
      "course_name": "Fisika Dasar"
    }
  ],
  "notification_sent_to": ["admin", "lecturer"]
}
```

### Kasus 3: Melebihi Kapasitas Ruangan

**Skenario:** Jumlah mahasiswa yang mendaftar melebihi kapasitas ruangan.

**Event:**
1. Ruangan A101 kapasitas: 30 mahasiswa
2. Admin ingin menambah jadwal dengan 35 mahasiswa di ruangan yang sama pada hari berbeda
3. Sistem memberikan warning

**Via Python:**
```python
response = requests.post(
    "http://localhost:5000/api/schedules",
    json={
        "course_code": "BIO101",
        "course_name": "Biology",
        "lecturer_name": "Dr. Siti",
        "day": "TUESDAY",
        "start_time": "10:00",
        "end_time": "12:00",
        "room_id": "A101",
        "num_students": 35  # Melebihi kapasitas 30!
    }
)

result = response.json()
# Result akan berisi warning tentang melebihi kapasitas
```

### Kasus 4: Melihat Semua Konflik

```python
import requests
import json

response = requests.get("http://localhost:5000/api/conflicts")
conflicts = response.json()

print(f"Total Konflik: {len(conflicts['data'])}")
print(json.dumps(conflicts, indent=2))

# Filter konflik per tipe
for conflict in conflicts['data']:
    if conflict['conflict_type'] == 'room_conflict':
        print(f"Room Conflict: {conflict['description']}")
```

### Kasus 5: Export Jadwal

```python
import requests
import csv

# Get all schedules
response = requests.get("http://localhost:5000/api/schedules")
schedules = response.json()['data']

# Export ke CSV
with open('jadwal_export.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=schedules[0].keys())
    writer.writeheader()
    writer.writerows(schedules)

print("Jadwal berhasil diexport ke jadwal_export.csv")
```

---

## 🔧 Troubleshooting

### Error 1: "ModuleNotFoundError: No module named 'flask'"

**Penyebab:** Dependencies belum terinstall

**Solusi:**
```powershell
# Pastikan virtual environment aktif
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Error 2: "Port 5000/5001 sudah digunakan"

**Penyebab:** Ada proses lain menggunakan port yang sama

**Solusi:**
```powershell
# Cari process yang menggunakan port 5000
netstat -ano | findstr :5000

# Kill process (ganti PID dengan nomor process)
taskkill /PID <PID> /F

# Atau ubah port di api.py dan web_dashboard.py:
# app.run(port=5002)  # Ubah ke port yang berbeda
```

### Error 3: "Permission denied: could not execute script"

**Penyebab:** PowerShell execution policy tidak mengizinkan script

**Solusi:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### Error 4: Tidak bisa akses dashboard di browser

**Penyebab:** Browser cache atau server tidak jalan

**Solusi:**
1. Pastikan web_dashboard.py sudah running (`python web_dashboard.py`)
2. Clear browser cache (Ctrl+Shift+Delete)
3. Coba URL: `http://127.0.0.1:5001` (ganti localhost)
4. Cek browser console untuk error message

### Error 5: API response error 400 atau 500

**Penyebab:** Invalid input atau error di server

**Solusi:**
1. Cek format data yang dikirim (sesuaikan dengan dokumentasi)
2. Lihat console/log di terminal tempat api.py running
3. Pastikan semua field required sudah diisi
4. Cek format waktu (harus HH:MM)
5. Cek nama hari (MONDAY, TUESDAY, dst)

---

## ❓ FAQ (Frequently Asked Questions)

### Q1: Apa bedanya menggunakan Dashboard vs API?

**Dashboard:**
- ✅ User-friendly interface
- ✅ Tidak perlu technical knowledge
- ✅ Visual representation yang bagus
- ❌ Terbatas untuk operasi dasar

**API:**
- ✅ Flexible untuk integrasi
- ✅ Bisa automation dengan scripts
- ✅ Programmable, bisa complex logic
- ❌ Butuh technical knowledge

**Saran:** Gunakan Dashboard untuk operasi manual, API untuk integrasi/automation.

---

### Q2: Apakah data jadwal tersimpan di database?

**Jawab:** Saat ini, data disimpan di memory (dalam aplikasi). Jika aplikasi direstart, data akan hilang.

**Untuk production, tambahkan database:**
```python
# Gunakan SQLAlchemy untuk connect ke database
from sqlalchemy import create_engine
engine = create_engine('sqlite:///schedule.db')
```

---

### Q3: Bagaimana cara menambah ruangan baru?

**Via Python Script:**
```python
import requests

response = requests.post(
    "http://localhost:5000/api/rooms",
    json={
        "room_id": "D401",
        "room_name": "Aula Besar",
        "capacity": 100,
        "building": "Gedung D"
    }
)
print(response.json())
```

Atau edit langsung di `schedule_system.py` bagian inisialisasi.

---

### Q4: Bagaimana cara mengubah jadwal yang sudah ada?

**Saat ini:** Tidak ada endpoint UPDATE, hanya bisa DELETE kemudian CREATE baru.

**Untuk menambah UPDATE:**
```python
# Di api.py, tambahkan:
@app.route('/api/schedules/<schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    # Implementation untuk update
    pass
```

---

### Q5: Bagaimana cara notification bekerja?

**Observer Pattern:**
1. Ada notifier (SchedulingService)
2. Ada subscribers (StudentObserver, LecturerObserver, AdminObserver)
3. Saat ada perubahan jadwal, notifier mengirim notifikasi ke semua subscribers
4. Subscribers menampilkan notifikasi

**Untuk tambah observer baru:**
```python
class ParentObserver(Observer):
    def update(self, event_type, schedule):
        print(f"Parent notification: {schedule.course_name}")

# Attach ke service
service.attach(ParentObserver())
```

---

### Q6: Bagaimana cara menjalankan di komputer lain?

1. Copy semua file project ke komputer lain
2. Install Python 3.8+ di komputer tersebut
3. Setup virtual environment: `python -m venv .venv`
4. Activate: `.\.venv\Scripts\Activate.ps1`
5. Install dependencies: `pip install -r requirements.txt`
6. Jalankan: `python api.py` dan `python web_dashboard.py`

---

### Q7: Bagaimana deploy ke production/cloud?

**Opsi 1: Heroku**
```bash
# Install Heroku CLI
heroku create my-schedule-app
git push heroku main
```

**Opsi 2: AWS/Azure/Google Cloud**
- Dockerize aplikasi
- Upload ke cloud platform
- Configure server & database

---

### Q8: Bagaimana cara testing?

```powershell
# Run all tests
python test_schedule_system.py

# Atau dengan pytest
pip install pytest
python -m pytest test_schedule_system.py -v
```

---

### Q9: Apa itu Observer Pattern yang digunakan?

**Observer Pattern** adalah design pattern untuk komunikasi one-to-many:
- 1 Subject (SchedulingService) mengirim notifikasi
- Multiple Observers (Mahasiswa, Dosen, Admin) menerima notifikasi

**Keuntungan:**
- Loose coupling antara komponen
- Real-time notification
- Scalable

---

### Q10: Bagaimana cara extend/customize sistem?

**Tambah conflict detection type baru:**
```python
# Di schedule_system.py
class ConflictType(Enum):
    ROOM_CONFLICT = "room_conflict"
    LECTURER_CONFLICT = "lecturer_conflict"
    TIME_OVERLAP = "time_overlap"
    CAPACITY_EXCEEDED = "capacity_exceeded"
    BUILDING_CONFLICT = "building_conflict"  # Tipe baru!
```

**Tambah field baru ke Schedule:**
```python
@dataclass
class Schedule:
    # ... existing fields ...
    notes: str = ""  # Field baru
    max_wait_time: int = 30  # Field baru
```

---

## 📞 Support & Bantuan

Jika mengalami masalah:

1. **Cek dokumentasi:** Baca README.md dan API_DOCS.md
2. **Lihat console log:** Error message biasanya ada di terminal
3. **Cek requirements:** Pastikan semua dependencies terinstall
4. **Restart aplikasi:** Kill proses dan jalankan ulang

---

## 📝 Catatan Penting

- ⚠️ **Data di-memory:** Semua data hilang saat aplikasi direstart
- ⚠️ **Development only:** Jangan gunakan di production tanpa modification
- ⚠️ **CORS enabled:** API bisa diakses dari domain manapun (ubah untuk production)
- ⚠️ **No authentication:** Tidak ada login/authentication (tambahkan untuk security)

---

## 🎓 Sumber Daya Tambahan

- [Flask Documentation](https://flask.palletsprojects.com/)
- [REST API Best Practices](https://restfulapi.net/)
- [Python Virtual Environment](https://docs.python.org/3/tutorial/venv.html)
- [Observer Pattern](https://refactoring.guru/design-patterns/observer)

---

**Versi Dokumentasi:** 1.0  
**Last Updated:** January 2026  
**For:** Sistem Jadwal & Ruangan

---

**Selamat mencoba! Semoga panduan ini membantu Anda menggunakan sistem dengan baik.** ✨
