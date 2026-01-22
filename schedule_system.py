"""
Sistem Manajemen Penjadwalan dengan Deteksi Konflik dan Pola Observer

Fitur Utama:
- Manajemen jadwal (CRUD)
- Deteksi konflik 3D (ruang, dosen, kapasitas)
- Pola Observer untuk notifikasi
- Mesin saran alternatif berbasis AI
"""

import logging
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# ENUMS
# ============================================================================

class DayOfWeek(Enum):
    """Hari-hari dalam seminggu"""
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6

class EventType(Enum):
    """Tipe-tipe peristiwa perubahan jadwal"""
    SCHEDULE_CREATED = "Jadwal dibuat"
    SCHEDULE_UPDATED = "Jadwal diperbarui"
    SCHEDULE_DELETED = "Jadwal dihapus"
    CONFLICT_DETECTED = "Konflik terdeteksi"

class ConflictType(Enum):
    """Tipe-tipe konflik jadwal"""
    ROOM_CONFLICT = "Konflik Ruangan"
    LECTURER_CONFLICT = "Konflik Dosen"
    CAPACITY_EXCEEDED = "Kapasitas Terlampaui"

# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class TimeSlot:
    """Merepresentasikan waktu (start_time dan end_time)"""
    start_time: str  # Format: "HH:MM"
    end_time: str    # Format: "HH:MM"

    def overlaps(self, other: 'TimeSlot') -> bool:
        """Periksa apakah slot waktu ini tumpang tindih dengan yang lain"""
        return not (self.end_time <= other.start_time or self.start_time >= other.end_time)
    
    def __str__(self) -> str:
        """Representasi string dari time slot"""
        return f"{self.start_time}-{self.end_time}"

@dataclass
class Room:
    """Merepresentasikan ruang kelas/ruangan"""
    room_id: str
    room_name: str
    capacity: int
    building: str = "Gedung Utama"

    def can_accommodate(self, num_students: int) -> bool:
        """Periksa apakah ruangan dapat menampung jumlah mahasiswa"""
        return num_students <= self.capacity

@dataclass
class Schedule:
    """Merepresentasikan jadwal kuliah"""
    schedule_id: str
    course_name: str
    course_code: str
    lecturer_name: str
    day: DayOfWeek
    time_slot: TimeSlot
    room: Room
    num_students: int
    krs_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        """Konversi jadwal ke dictionary"""
        return {
            'schedule_id': self.schedule_id,
            'course_name': self.course_name,
            'course_code': self.course_code,
            'lecturer_name': self.lecturer_name,
            'day': self.day.name,
            'time_slot': {
                'start_time': self.time_slot.start_time,
                'end_time': self.time_slot.end_time
            },
            'room': {
                'room_id': self.room.room_id,
                'room_name': self.room.room_name,
                'capacity': self.room.capacity
            },
            'num_students': self.num_students,
            'krs_id': self.krs_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

@dataclass
class ScheduleConflict:
    """Merepresentasikan konflik jadwal"""
    conflict_id: str
    conflict_type: ConflictType
    schedule_1: Schedule
    schedule_2: Optional[Schedule]
    description: str
    severity: str
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        """Konversi konflik ke dictionary"""
        return {
            'conflict_id': self.conflict_id,
            'conflict_type': self.conflict_type.value,
            'schedule_1': self.schedule_1.to_dict(),
            'schedule_2': self.schedule_2.to_dict() if self.schedule_2 else None,
            'description': self.description,
            'severity': self.severity,
            'created_at': self.created_at.isoformat()
        }

# ============================================================================
# OBSERVER PATTERN
# ============================================================================

class Observer(ABC):
    """Kelas Observer abstrak"""
    @abstractmethod
    def update(self, event_type: EventType, data: Dict) -> None:
        """Perbarui observer dengan notifikasi peristiwa"""
        pass

class StudentObserver(Observer):
    """Observer untuk mahasiswa"""
    def __init__(self, student_id: str, email: str):
        self.student_id = student_id
        self.email = email

    def update(self, event_type: EventType, data: Dict) -> None:
        """Beri tahu mahasiswa tentang perubahan jadwal"""
        message = self._format_message(event_type, data)
        logger.info(f"[EMAIL] Mahasiswa {self.student_id}: {message}")

    def _format_message(self, event_type: EventType, data: Dict) -> str:
        """Format pesan notifikasi"""
        if event_type == EventType.SCHEDULE_CREATED:
            return f"Jadwal baru untuk {data.get('course_name', 'Kursus')}"
        elif event_type == EventType.SCHEDULE_DELETED:
            return f"Jadwal {data.get('course_name', 'Kursus')} dibatalkan"
        else:
            return f"Jadwal diperbarui: {data.get('course_name', 'Kursus')}"

class LecturerObserver(Observer):
    """Observer untuk dosen"""
    def __init__(self, lecturer_id: str, email: str):
        self.lecturer_id = lecturer_id
        self.email = email

    def update(self, event_type: EventType, data: Dict) -> None:
        """Beri tahu dosen tentang perubahan jadwal"""
        message = self._format_message(event_type, data)
        logger.info(f"[EMAIL] Dosen {self.lecturer_id}: {message}")

    def _format_message(self, event_type: EventType, data: Dict) -> str:
        """Format pesan notifikasi"""
        if event_type == EventType.CONFLICT_DETECTED:
            return f"Konflik terdeteksi: {data.get('description', 'Lihat detail')}"
        else:
            return f"Jadwal berubah: {data.get('course_name', 'Kursus')}"

class AdminObserver(Observer):
    """Observer untuk administrator akademik"""
    def __init__(self, admin_id: str, email: str):
        self.admin_id = admin_id
        self.email = email

    def update(self, event_type: EventType, data: Dict) -> None:
        """Beri tahu admin tentang perubahan jadwal"""
        message = self._format_message(event_type, data)
        logger.info(f"[WARNING] Admin {self.admin_id}: {message}")

    def _format_message(self, event_type: EventType, data: Dict) -> str:
        """Format pesan notifikasi"""
        return f"{event_type.value}: {data.get('course_name', 'Event')}"

class ScheduleSubject:
    """Publisher/Subject untuk notifikasi jadwal (Observable)"""
    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer) -> None:
        """Lampirkan observer"""
        if observer not in self._observers:
            self._observers.append(observer)
            logger.info(f"[OK] Observer terlampir: {type(observer).__name__}")

    def detach(self, observer: Observer) -> None:
        """Lepaskan observer"""
        if observer in self._observers:
            self._observers.remove(observer)
            logger.info(f"[OK] Observer terlepas: {type(observer).__name__}")

    def notify(self, event_type: EventType, data: Dict) -> None:
        """Beri tahu semua observer"""
        for observer in self._observers:
            observer.update(event_type, data)

# ============================================================================
# CONFLICT DETECTION ENGINE
# ============================================================================

class ConflictDetectionEngine:
    """Mesin untuk mendeteksi konflik jadwal (deteksi konflik tiga dimensi)"""

    @staticmethod
    def detect_schedule_conflicts(schedules: List[Schedule]) -> List[ScheduleConflict]:
        """
        Deteksi semua konflik dalam daftar jadwal.
        
        Tipe Deteksi Konflik:
        1. Konflik Ruangan: Hari sama, waktu tumpang tindih, ruangan sama
        2. Konflik Dosen: Hari sama, waktu tumpang tindih, dosen sama
        3. Kapasitas Terlampaui: Jumlah mahasiswa > kapasitas ruangan
        
        Kompleksitas Waktu: O(n^2) untuk perbandingan jadwal
        """
        conflicts: List[ScheduleConflict] = []

        # Periksa pelanggaran kapasitas terlebih dahulu (O(n))
        for schedule in schedules:
            if not schedule.room.can_accommodate(schedule.num_students):
                conflict = ScheduleConflict(
                    conflict_id=f"cap_{schedule.schedule_id}",
                    conflict_type=ConflictType.CAPACITY_EXCEEDED,
                    schedule_1=schedule,
                    schedule_2=None,
                    description=f"Kapasitas ruangan terlampaui: {schedule.num_students} > {schedule.room.capacity}",
                    severity="TINGGI"
                )
                conflicts.append(conflict)
                logger.warning(f"[WARNING] Konflik kapasitas terdeteksi: {conflict.description}")

        # Periksa konflik ruangan dan dosen (O(n^2))
        for i, schedule1 in enumerate(schedules):
            for schedule2 in schedules[i+1:]:
                # Hanya periksa jika pada hari yang sama
                if schedule1.day != schedule2.day:
                    continue

                # Konflik ruangan
                if (schedule1.room.room_id == schedule2.room.room_id and
                    schedule1.time_slot.overlaps(schedule2.time_slot)):
                    conflict = ScheduleConflict(
                        conflict_id=f"room_{schedule1.schedule_id}_{schedule2.schedule_id}",
                        conflict_type=ConflictType.ROOM_CONFLICT,
                        schedule_1=schedule1,
                        schedule_2=schedule2,
                        description=f"Ruangan {schedule1.room.room_name} digunakan bersamaan",
                        severity="SANGAT TINGGI"
                    )
                    conflicts.append(conflict)
                    logger.warning(f"[WARNING] Konflik ruangan terdeteksi: {conflict.description}")

                # Konflik dosen
                if (schedule1.lecturer_name == schedule2.lecturer_name and
                    schedule1.time_slot.overlaps(schedule2.time_slot)):
                    conflict = ScheduleConflict(
                        conflict_id=f"lec_{schedule1.schedule_id}_{schedule2.schedule_id}",
                        conflict_type=ConflictType.LECTURER_CONFLICT,
                        schedule_1=schedule1,
                        schedule_2=schedule2,
                        description=f"Dosen {schedule1.lecturer_name} memiliki jadwal yang bertabrakan",
                        severity="SANGAT TINGGI"
                    )
                    conflicts.append(conflict)
                    logger.warning(f"[WARNING] Konflik dosen terdeteksi: {conflict.description}")

        return conflicts

    @staticmethod
    def get_conflict_summary(conflicts: List[ScheduleConflict]) -> Dict:
        """Dapatkan ringkasan konflik berdasarkan tipe"""
        summary = {
            'total': len(conflicts),
            'by_type': {}
        }

        for conflict_type in ConflictType:
            count = sum(1 for c in conflicts if c.conflict_type == conflict_type)
            summary['by_type'][conflict_type.value] = count

        return summary

# ============================================================================
# SCHEDULING SERVICE (Layanan Utama)
# ============================================================================

class SchedulingService(ScheduleSubject):
    """Layanan penjadwalan utama dengan operasi CRUD dan deteksi konflik"""

    def __init__(self):
        super().__init__()
        self.schedules: Dict[str, Schedule] = {}
        self.rooms: Dict[str, Room] = {}
        self.conflicts: List[ScheduleConflict] = []
        self.conflict_detection = ConflictDetectionEngine()

    # Manajemen Ruangan
    def add_room(self, room: Room) -> bool:
        """Tambahkan ruangan baru"""
        if room.room_id in self.rooms:
            logger.warning(f"Ruangan {room.room_id} sudah ada")
            return False
        self.rooms[room.room_id] = room
        logger.info(f"[OK] Ruangan ditambahkan: {room}")
        return True

    def get_room(self, room_id: str) -> Optional[Room]:
        """Dapatkan ruangan berdasarkan ID"""
        return self.rooms.get(room_id)

    def list_rooms(self) -> List[Room]:
        """Daftar semua ruangan"""
        return list(self.rooms.values())

    # Operasi CRUD Jadwal
    def create_schedule(self, schedule: Schedule) -> bool:
        """Buat jadwal baru"""
        if schedule.schedule_id in self.schedules:
            logger.warning(f"Jadwal {schedule.schedule_id} sudah ada")
            return False

        if not self._validate_schedule(schedule):
            return False

        self.schedules[schedule.schedule_id] = schedule
        logger.info(f"[OK] Jadwal dibuat: {schedule}")

        self._detect_and_notify_conflicts()
        self.notify(EventType.SCHEDULE_CREATED, schedule.to_dict())
        return True

    def update_schedule(self, schedule_id: str, updated_schedule: Schedule) -> bool:
        """Perbarui jadwal yang ada"""
        if schedule_id not in self.schedules:
            logger.warning(f"Jadwal {schedule_id} tidak ditemukan")
            return False

        if not self._validate_schedule(updated_schedule):
            return False

        old_schedule = self.schedules[schedule_id]
        updated_schedule.created_at = old_schedule.created_at
        updated_schedule.updated_at = datetime.now()
        self.schedules[schedule_id] = updated_schedule

        logger.info(f"[OK] Jadwal diperbarui: {updated_schedule}")

        self._detect_and_notify_conflicts()
        self.notify(EventType.SCHEDULE_UPDATED, updated_schedule.to_dict())
        return True

    def delete_schedule(self, schedule_id: str) -> bool:
        """Hapus jadwal"""
        if schedule_id not in self.schedules:
            logger.warning(f"Jadwal {schedule_id} tidak ditemukan")
            return False

        schedule = self.schedules.pop(schedule_id)
        logger.info(f"[OK] Jadwal dihapus: {schedule}")

        self._detect_and_notify_conflicts()
        self.notify(EventType.SCHEDULE_DELETED, schedule.to_dict())
        return True

    def get_schedule(self, schedule_id: str) -> Optional[Schedule]:
        """Dapatkan jadwal berdasarkan ID"""
        return self.schedules.get(schedule_id)

    def list_schedules(self) -> List[Schedule]:
        """Daftar semua jadwal"""
        return list(self.schedules.values())

    def get_schedules_by_day(self, day: DayOfWeek) -> List[Schedule]:
        """Dapatkan jadwal untuk hari tertentu"""
        return [s for s in self.schedules.values() if s.day == day]

    def get_schedules_by_room(self, room_id: str) -> List[Schedule]:
        """Dapatkan jadwal untuk ruangan tertentu"""
        return [s for s in self.schedules.values() if s.room.room_id == room_id]

    def get_schedules_by_lecturer(self, lecturer_name: str) -> List[Schedule]:
        """Dapatkan jadwal untuk dosen tertentu"""
        return [s for s in self.schedules.values() if s.lecturer_name == lecturer_name]

    def _validate_schedule(self, schedule: Schedule) -> bool:
        """Validasi jadwal sebelum pembuatan/pembaruan"""
        if schedule.room.room_id not in self.rooms:
            logger.error(f"Ruangan {schedule.room.room_id} tidak ditemukan")
            return False

        if not schedule.room.can_accommodate(schedule.num_students):
            logger.error(f"Kapasitas ruangan terlampaui: {schedule.num_students} > {schedule.room.capacity}")
            return False

        return True

    # Manajemen Konflik
    def _detect_and_notify_conflicts(self) -> None:
        """Deteksi konflik dalam jadwal saat ini dan beri tahu observer"""
        self.conflicts = self.conflict_detection.detect_schedule_conflicts(
            list(self.schedules.values())
        )

        if self.conflicts:
            logger.warning(f"[WARNING] {len(self.conflicts)} konflik terdeteksi!")
            for conflict in self.conflicts:
                logger.warning(f"   - {conflict}")
                self.notify(EventType.CONFLICT_DETECTED, conflict.to_dict())

    def get_conflicts(self) -> List[ScheduleConflict]:
        """Dapatkan semua konflik saat ini"""
        return self.conflicts

    def get_conflicts_for_schedule(self, schedule_id: str) -> List[ScheduleConflict]:
        """Dapatkan konflik yang melibatkan jadwal tertentu"""
        return [c for c in self.conflicts
                if c.schedule_1.schedule_id == schedule_id or
                   (c.schedule_2 and c.schedule_2.schedule_id == schedule_id)]

    def get_conflict_summary(self) -> Dict:
        """Dapatkan ringkasan konflik"""
        return self.conflict_detection.get_conflict_summary(self.conflicts)


# ============================================================================
# SCHEDULING SUGGESTION ENGINE
# ============================================================================

class SchedulingSuggestionEngine:
    """Menghasilkan saran jadwal alternatif untuk mengatasi konflik"""

    def __init__(self, scheduling_service: SchedulingService):
        self.service = scheduling_service

    def suggest_alternatives(self, conflicted_schedule: Schedule,
                           available_slots: List[Tuple[DayOfWeek, TimeSlot, Room]],
                           num_suggestions: int = 3) -> List[Dict]:
        """Sarankan jadwal alternatif untuk kursus yang berkonflik"""
        suggestions = []

        # Filter slot yang tersedia berdasarkan kapasitas
        valid_slots = [
            slot for slot in available_slots
            if slot[2].can_accommodate(conflicted_schedule.num_students)
        ]

        # Nilai setiap slot
        def preference_score(slot: Tuple[DayOfWeek, TimeSlot, Room]) -> int:
            day, time_slot, room = slot

            # Preferensi ruangan (lebih suka ruangan lebih besar dengan kapasitas ekstra)
            room_score = min(room.capacity - conflicted_schedule.num_students, 50)

            # Preferensi waktu (pagi lebih baik dari malam)
            hour = int(time_slot.start_time.split(':')[0])
            time_preference = 0
            if 8 <= hour < 12:
                time_preference = 10
            elif 12 <= hour < 17:
                time_preference = 8
            else:
                time_preference = 3

            day_distance = abs(day.value - conflicted_schedule.day.value)
            day_preference = 10 - day_distance

            return time_preference + day_preference

        sorted_slots = sorted(valid_slots, key=preference_score, reverse=True)

        for slot in sorted_slots[:num_suggestions]:
            day, time_slot, room = slot
            disruption = self._calculate_disruption(conflicted_schedule, day, time_slot)

            suggestion = {
                'day': day.name,
                'time_slot': {
                    'start_time': time_slot.start_time,
                    'end_time': time_slot.end_time
                },
                'room': {
                    'room_id': room.room_id,
                    'room_name': room.room_name,
                    'capacity': room.capacity
                },
                'disruption_score': disruption
            }
            suggestions.append(suggestion)
        
        logger.info(f"Suggestions generated: {suggestions}")
        return suggestions

    def _calculate_disruption(self, original: Schedule, new_day: DayOfWeek,
                             new_time: TimeSlot) -> int:
        """Hitung skor gangguan (0-10, lebih rendah lebih baik)"""
        disruption = 0

        if original.day != new_day:
            disruption += 2

        hour_diff = abs(int(original.time_slot.start_time.split(':')[0]) - 
                       int(new_time.start_time.split(':')[0]))
        if hour_diff > 3:
            disruption += 4
        elif hour_diff > 0:
            disruption += 2

        if int(new_time.start_time.split(':')[0]) >= 17:
            disruption += 2

        return min(disruption, 10)


# ============================================================================
# DASHBOARD & REPORTING
# ============================================================================

class DashboardService:
    """Layanan untuk dashboard dan pelaporan"""

    def __init__(self, scheduling_service: SchedulingService):
        self.service = scheduling_service

    def get_dashboard_summary(self) -> Dict:
        """Dapatkan ringkasan dashboard keseluruhan"""
        schedules = self.service.list_schedules()
        conflicts = self.service.get_conflicts()

        return {
            'total_schedules': len(schedules),
            'total_rooms': len(self.service.list_rooms()),
            'total_conflicts': len(conflicts),
            'conflict_summary': self.service.get_conflict_summary(),
            'schedules_by_day': self._count_schedules_by_day(schedules),
        }

    def _count_schedules_by_day(self, schedules: List[Schedule]) -> Dict:
        """Hitung jadwal berdasarkan hari"""
        counts = {day.name: 0 for day in DayOfWeek}
        for schedule in schedules:
            counts[schedule.day.name] += 1
        return counts

    def get_room_stats(self) -> Dict:
        """Dapatkan statistik untuk semua ruangan"""
        rooms = self.service.list_rooms()
        room_stats = {}

        for room in rooms:
            room_schedules = self.service.get_schedules_by_room(room.room_id)
            room_stats[room.room_id] = {
                'room_name': room.room_name,
                'capacity': room.capacity,
                'schedules': len(room_schedules),
                'utilization_percent': round((len(room_schedules) / (10 * 5)) * 100, 2)
            }

        return room_stats

    def get_conflict_report(self) -> Dict:
        """Dapatkan laporan konflik terperinci"""
        conflicts = self.service.get_conflicts()

        report = {
            'timestamp': datetime.now().isoformat(),
            'total_conflicts': len(conflicts),
            'conflicts': [c.to_dict() for c in conflicts],
            'summary': self.service.get_conflict_summary()
        }

        return report

    def export_conflict_report_json(self, filename: str) -> bool:
        """Ekspor laporan konflik ke file JSON"""
        try:
            report = self.get_conflict_report()
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            logger.info(f"[OK] Laporan konflik diekspor ke {filename}")
            return True
        except Exception as e:
            logger.error(f"[ERROR] Gagal mengekspor laporan konflik: {e}")
            return False

    def print_schedule_table(self) -> None:
        """Cetak semua jadwal dalam format tabel"""
        schedules = self.service.list_schedules()

        if not schedules:
            print("Tidak ada jadwal ditemukan.")
            return

        print("\n" + "=" * 120)
        print("TABEL JADWAL".center(120))
        print("=" * 120)
        print(f"{'Kursus':<20} {'Kode':<8} {'Dosen':<15} {'Hari':<10} {'Waktu':<12} {'Ruang':<12} {'Mahasiswa':<10}")
        print("-" * 120)

        for schedule in sorted(schedules, key=lambda s: (s.day.value, s.time_slot.start_time)):
            print(f"{schedule.course_name:<20} {schedule.course_code:<8} {schedule.lecturer_name:<15} "
                  f"{schedule.day.name:<10} {str(schedule.time_slot):<12} {schedule.room.room_name:<12} "
                  f"{schedule.num_students:<10}")

        print("=" * 120 + "\n")

    def print_conflicts(self) -> None:
        """Cetak semua konflik"""
        conflicts = self.service.get_conflicts()

        if not conflicts:
            print("[OK] Tidak ada konflik ditemukan!")
            return

        print("\n" + "=" * 120)
        print("KONFLIK JADWAL".center(120))
        print("=" * 120)

        for i, conflict in enumerate(conflicts, 1):
            print(f"\n{i}. [{conflict.conflict_type.value.upper()}] - Tingkat Keparahan: {conflict.severity}")
            print(f"   Deskripsi: {conflict.description}")
            print(f"   Jadwal 1: {conflict.schedule_1}")
            if conflict.schedule_2:
                print(f"   Jadwal 2: {conflict.schedule_2}")

        print("\n" + "=" * 120 + "\n")

    def print_room_schedule(self, room_id: str) -> None:
        """Cetak jadwal untuk ruangan tertentu"""
        room = self.service.get_room(room_id)
        if not room:
            print(f"Ruangan {room_id} tidak ditemukan.")
            return

        schedules = self.service.get_schedules_by_room(room_id)

        print(f"\n{'='*100}")
        print(f"JADWAL RUANGAN: {room} - Kapasitas: {room.capacity}".center(100))
        print(f"{'='*100}")

        if not schedules:
            print("Tidak ada jadwal untuk ruangan ini.")
        else:
            print(f"{'Hari':<12} {'Waktu':<12} {'Kursus':<25} {'Dosen':<15} {'Mahasiswa':<10}")
            print("-" * 100)
            for schedule in sorted(schedules, key=lambda s: (s.day.value, s.time_slot.start_time)):
                print(f"{schedule.day.name:<12} {str(schedule.time_slot):<12} {schedule.course_name:<25} "
                      f"{schedule.lecturer_name:<15} {schedule.num_students:<10}")

        print(f"{'='*100}\n")
