"""Modul kelas induk abstrak (Base Class) untuk sistem SmartFleet."""

from abc import ABC, abstractmethod
import re
from typing import Any


class Vehicle(ABC):
    """Kelas induk abstrak yang mendefinisikan kontrak untuk semua kendaraan."""

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        daily_rate: float,
        mileage: float = 0.0,
        is_available: bool = True,
    ) -> None:
        if not self.validate_license_plate(license_plate):
            raise ValueError(
                f"Format plat nomor tidak valid: '{license_plate}'. "
                "Gunakan format standar Indonesia (contoh: 'DB 1234 AA')."
            )

        self.vehicle_id: str = vehicle_id
        self.brand: str = brand
        self.model: str = model
        self.license_plate: str = license_plate.strip().upper()
        self.daily_rate: float = daily_rate
        self.__mileage: float = 0.0
        self.mileage = mileage  # Lewat setter agar langsung tervalidasi
        self.is_available: bool = is_available

    @staticmethod
    def validate_license_plate(license_plate: str) -> bool:
        """Memvalidasi format plat nomor kendaraan Indonesia (contoh: DB 1234 AA)."""
        if not isinstance(license_plate, str):
            return False
        pattern = r"^[A-Z]{1,2}\s?\d{1,4}\s?[A-Z]{1,3}$"
        return bool(re.match(pattern, license_plate.strip().upper()))

    @property
    def mileage(self) -> float:
        """Getter untuk membaca jarak tempuh (odometer) kendaraan."""
        return self.__mileage

    @mileage.setter
    def mileage(self, value: float) -> None:
        """Setter tervalidasi untuk jarak tempuh; menolak nilai negatif atau mundur."""
        if value < 0:
            raise ValueError("Jarak tempuh (mileage) tidak boleh bernilai negatif.")
        if value < self.__mileage:
            raise ValueError(
                f"Jarak tempuh baru ({value:,.1f} km) tidak boleh lebih kecil "
                f"dari jarak tempuh saat ini ({self.__mileage:,.1f} km)."
            )
        self.__mileage = float(value)

    @abstractmethod
    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung total biaya sewa kendaraan berdasarkan durasi hari.

        Wajib di-override oleh setiap kelas anak konkret.
        """
        pass

    @abstractmethod
    def get_energy_efficiency(self) -> str:
        """Mengembalikan informasi efisiensi energi kendaraan.

        Wajib di-override oleh setiap kelas anak konkret.
        """
        pass

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Mengonversi atribut kendaraan menjadi dictionary untuk serialisasi JSON."""
        pass

    def get_basic_info(self) -> str:
        """Mengembalikan ringkasan identitas dasar kendaraan."""
        status = "Tersedia" if self.is_available else "Sedang Disewa"
        return (
            f"[{self.vehicle_id}] {self.brand} {self.model} "
            f"({self.license_plate}) - Rp{self.daily_rate:,.0f}/hari | "
            f"Odometer: {self.mileage:,.1f} km | {status}"
        )

    def __str__(self) -> str:
        return self.get_basic_info()