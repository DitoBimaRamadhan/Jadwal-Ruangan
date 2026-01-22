"""
REST API untuk Sistem Manajemen Penjadwalan
Menggunakan Flask untuk menyediakan endpoint HTTP untuk sistem penjadwalan
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, time
from typing import Dict, Any, Tuple
import json
import logging
from schedule_system import (
    SchedulingService, Room, Schedule, TimeSlot, DayOfWeek, 
    ConflictDetectionEngine, SchedulingSuggestionEngine, DashboardService,
    StudentObserver, LecturerObserver, AdminObserver, EventType
)

# Inisialisasi aplikasi Flask
app = Flask(__name__)
CORS(app)

# Konfigurasi logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inisialisasi service
service = SchedulingService()
dashboard = DashboardService(service)

# Tambah default observers
admin = AdminObserver("admin", "admin@university.edu")
service.attach(admin)


# ============================================================================
# FUNGSI UTILITAS
# ============================================================================

def success_response(data: Any, status_code: int = 200, message: str = "Berhasil"):
    """Buat respons JSON yang sukses"""
    return jsonify({
        "status": "success",
        "message": message,
        "data": data
    }), status_code


def error_response(message: str, status_code: int = 400, details: str = None):
    """Buat respons JSON error"""
    response = {
        "status": "error",
        "message": message
    }
    if details:
        response["details"] = details
    return jsonify(response), status_code


def parse_time_string(time_str: str) -> str:
    """Parsing string waktu dalam format HH:MM"""
    try:
        # Validate format but return as string
        datetime.strptime(time_str, "%H:%M")
        return time_str
    except ValueError:
        raise ValueError(f"Format waktu tidak valid. Gunakan HH:MM")


def parse_day_string(day_str: str) -> DayOfWeek:
    """Parsing string hari ke enum DayOfWeek"""
    try:
        return DayOfWeek[day_str.upper()]
    except KeyError:
        raise ValueError(f"Hari tidak valid. Gunakan: {', '.join([d.name for d in DayOfWeek])}")


def schedule_to_dict(schedule: Schedule) -> Dict:
    """Konversi objek Schedule ke dictionary"""
    return {
        "schedule_id": schedule.schedule_id,
        "course_name": schedule.course_name,
        "course_code": schedule.course_code,
        "lecturer_name": schedule.lecturer_name,
        "day": schedule.day.name,
        "time_slot": str(schedule.time_slot),
        "start_time": schedule.time_slot.start_time,
        "end_time": schedule.time_slot.end_time,
        "room_id": schedule.room.room_id,
        "room_name": schedule.room.room_name,
        "capacity": schedule.room.capacity,
        "num_students": schedule.num_students,
        "building": schedule.room.building,
        "krs_id": schedule.krs_id,
        "created_at": schedule.created_at.isoformat(),
        "updated_at": schedule.updated_at.isoformat()
    }


def room_to_dict(room: Room) -> Dict:
    """Konversi objek Room ke dictionary"""
    return {
        "room_id": room.room_id,
        "room_name": room.room_name,
        "capacity": room.capacity,
        "building": room.building
    }


def conflict_to_dict(conflict) -> Dict:
    """Konversi objek ScheduleConflict ke dictionary"""
    result = {
        "conflict_type": conflict.conflict_type.value,
        "description": conflict.description,
        "severity": conflict.severity,
        "schedule_1": schedule_to_dict(conflict.schedule_1)
    }
    if conflict.schedule_2:
        result["schedule_2"] = schedule_to_dict(conflict.schedule_2)
    return result


# ============================================================================
# ENDPOINT KESEHATAN & INFORMASI
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint pengecekan kesehatan"""
    return success_response({
        "status": "sehat",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0"
    }, message="API sedang berjalan")


@app.route('/api/info', methods=['GET'])
def api_info():
    """Dapatkan informasi API"""
    return success_response({
        "name": "API Sistem Manajemen Penjadwalan",
        "version": "1.0",
        "description": "REST API untuk manajemen jadwal akademik dengan deteksi konflik",
        "features": [
            "Manajemen ruangan",
            "Operasi CRUD jadwal",
            "Deteksi konflik 3D",
            "Notifikasi pola Observer",
            "Saran berbasis AI",
            "Dasbor dan pelaporan"
        ],
        "endpoints": "/api/docs"
    }, message="API Information")


@app.route('/api/docs', methods=['GET'])
def api_docs():
    """Dokumentasi API"""
    docs = {
        "title": "API Sistem Manajemen Penjadwalan",
        "version": "1.0",
        "baseUrl": "/api",
        "endpoints": {
            "Ruangan": {
                "POST /rooms": "Buat ruangan baru",
                "GET /rooms": "Daftar semua ruangan",
                "GET /rooms/{room_id}": "Dapatkan detail ruangan"
            },
            "Jadwal": {
                "POST /schedules": "Buat jadwal baru",
                "GET /schedules": "Daftar semua jadwal",
                "GET /schedules/{schedule_id}": "Dapatkan detail jadwal",
                "PUT /schedules/{schedule_id}": "Perbarui jadwal",
                "DELETE /schedules/{schedule_id}": "Hapus jadwal",
                "GET /schedules/lecturer/{lecturer_name}": "Dapatkan jadwal per dosen",
                "GET /schedules/room/{room_id}": "Dapatkan jadwal per ruangan",
                "GET /schedules/day/{day}": "Dapatkan jadwal per hari"
            },
            "Konflik": {
                "GET /conflicts": "Dapatkan semua konflik",
                "GET /conflicts/{schedule_id}": "Dapatkan konflik untuk jadwal",
                "GET /conflicts/summary": "Dapatkan ringkasan konflik"
            },
            "Saran": {
                "POST /suggestions": "Dapatkan saran jadwal alternatif"
            },
            "Dasbor": {
                "GET /dashboard/summary": "Dapatkan ringkasan dasbor",
                "GET /dashboard/conflicts": "Dapatkan laporan konflik",
                "GET /dashboard/room-schedule/{room_id}": "Dapatkan jadwal ruangan"
            }
        }
    }
    return success_response(docs, message="Dokumentasi API")


# ============================================================================
# ENDPOINT RUANGAN
# ============================================================================

@app.route('/api/rooms', methods=['POST'])
def create_room():
    """Buat ruangan baru"""
    try:
        data = request.get_json()
        
        # Validasi field yang diperlukan
        required_fields = ['room_id', 'room_name', 'capacity']
        if not all(field in data for field in required_fields):
            return error_response(f"Field yang hilang: {', '.join(required_fields)}")
        
        room = Room(
            room_id=data['room_id'],
            room_name=data['room_name'],
            capacity=int(data['capacity']),
            building=data.get('building', 'Gedung Utama')
        )
        
        service.add_room(room)
        logger.info(f"Ruangan dibuat: {room.room_id}")
        
        return success_response(room_to_dict(room), 201, "Ruangan berhasil dibuat")
    
    except Exception as e:
        logger.error(f"Kesalahan membuat ruangan: {str(e)}")
        return error_response(f"Kesalahan membuat ruangan: {str(e)}", 500)


@app.route('/api/rooms', methods=['GET'])
def list_rooms():
    """Daftar semua ruangan"""
    try:
        rooms = service.list_rooms()
        return success_response(
            [room_to_dict(room) for room in rooms],
            message=f"Berhasil mengambil {len(rooms)} ruangan"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendaftar ruangan: {str(e)}")
        return error_response(f"Kesalahan mendaftar ruangan: {str(e)}", 500)


@app.route('/api/rooms/<room_id>', methods=['GET'])
def get_room(room_id):
    """Dapatkan detail ruangan"""
    try:
        room = service.get_room(room_id)
        if not room:
            return error_response(f"Ruangan {room_id} tidak ditemukan", 404)
        return success_response(room_to_dict(room), message="Ruangan berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan ruangan: {str(e)}")
        return error_response(f"Kesalahan mendapatkan ruangan: {str(e)}", 500)


# ============================================================================
# ENDPOINT JADWAL
# ============================================================================

@app.route('/api/schedules', methods=['POST'])
def create_schedule():
    """Buat jadwal baru"""
    try:
        data = request.get_json()
        
        # Validasi field yang diperlukan
        required_fields = ['schedule_id', 'course_name', 'course_code', 
                          'lecturer_name', 'day', 'start_time', 'end_time',
                          'room_id', 'num_students']
        if not all(field in data for field in required_fields):
            return error_response(f"Field yang hilang: {', '.join(required_fields)}")
        
        # Parsing waktu dan hari
        start_time = parse_time_string(data['start_time'])
        end_time = parse_time_string(data['end_time'])
        day = parse_day_string(data['day'])
        
        # Ambil ruangan
        room = service.get_room(data['room_id'])
        if not room:
            return error_response(f"Ruangan {data['room_id']} tidak ditemukan", 404)
        
        # Buat time slot
        time_slot = TimeSlot(start_time, end_time)
        
        # Buat jadwal
        schedule = Schedule(
            schedule_id=data['schedule_id'],
            course_name=data['course_name'],
            course_code=data['course_code'],
            lecturer_name=data['lecturer_name'],
            day=day,
            time_slot=time_slot,
            room=room,
            num_students=int(data['num_students']),
            krs_id=data.get('krs_id')
        )
        
        service.create_schedule(schedule)
        logger.info(f"Jadwal dibuat: {schedule.schedule_id}")
        
        return success_response(schedule_to_dict(schedule), 201, "Jadwal berhasil dibuat")
    
    except ValueError as e:
        return error_response(f"Input tidak valid: {str(e)}", 400)
    except Exception as e:
        logger.error(f"Kesalahan membuat jadwal: {str(e)}")
        return error_response(f"Kesalahan membuat jadwal: {str(e)}", 500)


@app.route('/api/schedules', methods=['GET'])
def list_schedules():
    """Daftar semua jadwal"""
    try:
        schedules = service.list_schedules()
        return success_response(
            [schedule_to_dict(schedule) for schedule in schedules],
            message=f"Berhasil mengambil {len(schedules)} jadwal"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendaftar jadwal: {str(e)}")
        return error_response(f"Kesalahan mendaftar jadwal: {str(e)}", 500)


@app.route('/api/schedules/<schedule_id>', methods=['GET'])
def get_schedule(schedule_id):
    """Dapatkan detail jadwal"""
    try:
        schedule = service.get_schedule(schedule_id)
        if not schedule:
            return error_response(f"Jadwal {schedule_id} tidak ditemukan", 404)
        return success_response(schedule_to_dict(schedule), message="Jadwal berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan jadwal: {str(e)}")
        return error_response(f"Kesalahan mendapatkan jadwal: {str(e)}", 500)


@app.route('/api/schedules/<schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """Perbarui jadwal"""
    try:
        data = request.get_json()
        
        # Ambil jadwal yang sudah ada
        existing = service.get_schedule(schedule_id)
        if not existing:
            return error_response(f"Jadwal {schedule_id} tidak ditemukan", 404)
        
        # Parsing waktu dan hari jika disediakan
        start_time = parse_time_string(data.get('start_time', existing.time_slot.start_time.strftime("%H:%M")))
        end_time = parse_time_string(data.get('end_time', existing.time_slot.end_time.strftime("%H:%M")))
        day = parse_day_string(data.get('day', existing.day.name))
        
        # Ambil ruangan jika disediakan
        room_id = data.get('room_id', existing.room.room_id)
        room = service.get_room(room_id)
        if not room:
            return error_response(f"Ruangan {room_id} tidak ditemukan", 404)
        
        # Buat jadwal yang diperbarui
        updated_schedule = Schedule(
            schedule_id=schedule_id,
            course_name=data.get('course_name', existing.course_name),
            course_code=data.get('course_code', existing.course_code),
            lecturer_name=data.get('lecturer_name', existing.lecturer_name),
            day=day,
            time_slot=TimeSlot(start_time, end_time),
            room=room,
            num_students=int(data.get('num_students', existing.num_students)),
            krs_id=data.get('krs_id', existing.krs_id)
        )
        
        service.update_schedule(schedule_id, updated_schedule)
        logger.info(f"Jadwal diperbarui: {schedule_id}")
        
        return success_response(schedule_to_dict(updated_schedule), message="Jadwal berhasil diperbarui")
    
    except ValueError as e:
        return error_response(f"Input tidak valid: {str(e)}", 400)
    except Exception as e:
        logger.error(f"Kesalahan memperbarui jadwal: {str(e)}")
        return error_response(f"Kesalahan memperbarui jadwal: {str(e)}", 500)


@app.route('/api/schedules/<schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """Hapus jadwal"""
    try:
        service.delete_schedule(schedule_id)
        logger.info(f"Jadwal dihapus: {schedule_id}")
        return success_response({"deleted": schedule_id}, message="Jadwal berhasil dihapus")
    except Exception as e:
        logger.error(f"Kesalahan menghapus jadwal: {str(e)}")
        return error_response(f"Kesalahan menghapus jadwal: {str(e)}", 500)


# ============================================================================
# ENDPOINT QUERY JADWAL
# ============================================================================

@app.route('/api/schedules/lecturer/<lecturer_name>', methods=['GET'])
def get_schedules_by_lecturer(lecturer_name):
    """Dapatkan jadwal berdasarkan nama dosen"""
    try:
        schedules = service.get_schedules_by_lecturer(lecturer_name)
        return success_response(
            [schedule_to_dict(schedule) for schedule in schedules],
            message=f"Berhasil mengambil {len(schedules)} jadwal untuk {lecturer_name}"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan jadwal per dosen: {str(e)}")
        return error_response(f"Kesalahan mendapatkan jadwal: {str(e)}", 500)


@app.route('/api/schedules/room/<room_id>', methods=['GET'])
def get_schedules_by_room(room_id):
    """Dapatkan jadwal berdasarkan ruangan"""
    try:
        schedules = service.get_schedules_by_room(room_id)
        return success_response(
            [schedule_to_dict(schedule) for schedule in schedules],
            message=f"Berhasil mengambil {len(schedules)} jadwal untuk ruangan {room_id}"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan jadwal per ruangan: {str(e)}")
        return error_response(f"Kesalahan mendapatkan jadwal: {str(e)}", 500)


@app.route('/api/schedules/day/<day>', methods=['GET'])
def get_schedules_by_day(day):
    """Dapatkan jadwal berdasarkan hari"""
    try:
        day_enum = parse_day_string(day)
        schedules = service.get_schedules_by_day(day_enum)
        return success_response(
            [schedule_to_dict(schedule) for schedule in schedules],
            message=f"Berhasil mengambil {len(schedules)} jadwal untuk {day}"
        )
    except ValueError as e:
        return error_response(f"Hari tidak valid: {str(e)}", 400)
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan jadwal per hari: {str(e)}")
        return error_response(f"Kesalahan mendapatkan jadwal: {str(e)}", 500)


# ============================================================================
# ENDPOINT KONFLIK
# ============================================================================

@app.route('/api/conflicts', methods=['GET'])
def get_conflicts():
    """Dapatkan semua konflik"""
    try:
        conflicts = service.get_conflicts()
        return success_response(
            [conflict_to_dict(conflict) for conflict in conflicts],
            message=f"Berhasil mengambil {len(conflicts)} konflik"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan konflik: {str(e)}")
        return error_response(f"Kesalahan mendapatkan konflik: {str(e)}", 500)


@app.route('/api/conflicts/<schedule_id>', methods=['GET'])
def get_conflicts_for_schedule(schedule_id):
    """Dapatkan konflik untuk jadwal spesifik"""
    try:
        conflicts = service.get_conflicts_for_schedule(schedule_id)
        return success_response(
            [conflict_to_dict(conflict) for conflict in conflicts],
            message=f"Berhasil mengambil {len(conflicts)} konflik untuk jadwal {schedule_id}"
        )
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan konflik: {str(e)}")
        return error_response(f"Kesalahan mendapatkan konflik: {str(e)}", 500)


@app.route('/api/conflicts/summary', methods=['GET'])
def get_conflict_summary():
    """Dapatkan statistik ringkasan konflik"""
    try:
        conflicts = service.get_conflicts()
        summary = service.get_conflict_summary()
        return success_response(summary, message="Ringkasan konflik berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan ringkasan konflik: {str(e)}")
        return error_response(f"Kesalahan mendapatkan ringkasan konflik: {str(e)}", 500)


# ============================================================================
# ENDPOINT SARAN
# ============================================================================

@app.route('/api/suggestions', methods=['POST'])
def get_suggestions():
    """Dapatkan saran jadwal alternatif"""
    try:
        data = request.get_json()
        
        # Validasi field yang diperlukan
        if 'schedule_id' not in data:
            return error_response("schedule_id hilang")
        
        schedule = service.get_schedule(data['schedule_id'])
        if not schedule:
            return error_response(f"Jadwal {data['schedule_id']} tidak ditemukan", 404)
        
        # Buat available slots dengan ruangan (untuk demo)
        available_slots = []
        rooms = service.list_rooms()
        
        for day in DayOfWeek:
            for hour in range(7, 18):
                for minute in [0, 30]:
                    start = f"{hour:02d}:{minute:02d}"
                    end = f"{hour + 1:02d}:{minute:02d}"
                    for room in rooms:
                        available_slots.append((day, TimeSlot(start, end), room))
        
        # Dapatkan saran
        engine = SchedulingSuggestionEngine(service)
        suggestions = engine.suggest_alternatives(
            schedule,
            available_slots,
            num_suggestions=data.get('num_suggestions', 3)
        )
        
        result = {
            "original_schedule": schedule_to_dict(schedule),
            "suggestions": []
        }
        
        for i, suggestion in enumerate(suggestions):
            try:
                result["suggestions"].append({
                    "rank": i + 1,
                    "day": suggestion.get('day', ''),
                    "time_slot": suggestion.get('time_slot', {}),
                    "room": suggestion.get('room', {}),
                    "disruption_score": suggestion.get('disruption_score', 0)
                })
            except KeyError as ke:
                logger.error(f"KeyError in suggestion {i}: {ke}")
                logger.error(f"Suggestion content: {suggestion}")
                raise
        
        return success_response(result, message="Saran berhasil dibuat")
    
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan saran: {str(e)}")
        return error_response(f"Kesalahan mendapatkan saran: {str(e)}", 500)


# ============================================================================
# ENDPOINT DASBOR
# ============================================================================

@app.route('/api/dashboard/summary', methods=['GET'])
def dashboard_summary():
    """Dapatkan ringkasan dasbor"""
    try:
        summary = dashboard.get_dashboard_summary()
        return success_response(summary, message="Ringkasan dasbor berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan ringkasan dasbor: {str(e)}")
        return error_response(f"Kesalahan mendapatkan ringkasan: {str(e)}", 500)


@app.route('/api/dashboard/conflicts', methods=['GET'])
def dashboard_conflicts():
    """Dapatkan laporan konflik"""
    try:
        report = dashboard.get_conflict_report()
        return success_response(report, message="Laporan konflik berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan laporan konflik: {str(e)}")
        return error_response(f"Kesalahan mendapatkan laporan: {str(e)}", 500)


@app.route('/api/dashboard/room-schedule/<room_id>', methods=['GET'])
def dashboard_room_schedule(room_id):
    """Dapatkan jadwal ruangan"""
    try:
        room = service.get_room(room_id)
        if not room:
            return error_response(f"Ruangan {room_id} tidak ditemukan", 404)
        
        schedules = service.get_schedules_by_room(room_id)
        
        result = {
            "room": room_to_dict(room),
            "schedules": [schedule_to_dict(schedule) for schedule in schedules],
            "total_schedules": len(schedules),
            "utilization": {
                "occupied_slots": len(schedules),
                "available_slots": 80 - len(schedules),
                "utilization_rate": f"{(len(schedules) / 80) * 100:.1f}%"
            }
        }
        
        return success_response(result, message="Jadwal ruangan berhasil diambil")
    except Exception as e:
        logger.error(f"Kesalahan mendapatkan jadwal ruangan: {str(e)}")
        return error_response(f"Kesalahan mendapatkan jadwal ruangan: {str(e)}", 500)


# ============================================================================
# ENDPOINT OBSERVER
# ============================================================================

@app.route('/api/observers', methods=['POST'])
def attach_observer():
    """Lampirkan sebuah observer"""
    try:
        data = request.get_json()
        
        observer_type = data.get('type', 'admin').lower()
        observer_id = data.get('id', 'obs_1')
        name = data.get('name', 'Observer')
        email = data.get('email', 'observer@university.edu')
        
        if observer_type == 'student':
            observer = StudentObserver(observer_id, name, email)
        elif observer_type == 'lecturer':
            observer = LecturerObserver(observer_id, name, email)
        elif observer_type == 'admin':
            observer = AdminObserver(observer_id, name, email)
        else:
            return error_response(f"Jenis observer tidak valid: {observer_type}", 400)
        
        service.attach(observer)
        logger.info(f"Observer dilampirkan: {observer_type} - {observer_id}")
        
        return success_response({
            "type": observer_type,
            "id": observer_id,
            "name": name,
            "email": email
        }, 201, "Observer berhasil dilampirkan")
    
    except Exception as e:
        logger.error(f"Kesalahan melampirkan observer: {str(e)}")
        return error_response(f"Kesalahan melampirkan observer: {str(e)}", 500)


# ============================================================================
# PENANGANAN ERROR
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Tangani error 404"""
    return error_response("Endpoint tidak ditemukan", 404)


@app.errorhandler(405)
def method_not_allowed(error):
    """Tangani error 405"""
    return error_response("Metode tidak diizinkan", 405)


@app.errorhandler(500)
def internal_error(error):
    """Tangani error 500"""
    return error_response("Kesalahan server internal", 500)


# ============================================================================
# UTAMA
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("Sistem Manajemen Penjadwalan - Server REST API")
    print("="*80)
    print("\n📡 Server API Dimulai...")
    print(f"🌐 Server: http://localhost:5000")
    print(f"📚 Dokumentasi API: http://localhost:5000/api/docs")
    print(f"❤️  Pengecekan Kesehatan: http://localhost:5000/api/health")
    print("\nEndpoint:")
    print("  Ruangan:   POST, GET /api/rooms")
    print("  Jadwal:    POST, GET, PUT, DELETE /api/schedules")
    print("  Konflik:   GET /api/conflicts")
    print("  Dasbor:    GET /api/dashboard/...")
    print("  Saran:     POST /api/suggestions")
    print("\n" + "="*80 + "\n")
    
    # Jalankan aplikasi Flask
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
