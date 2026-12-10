"""Modul kelas induk abstrak (Base Class) untuk sistem SmartFleet."""

from abc import ABC, abstractmethod
import math
import re
from typing import Any

from exceptions.custom_exceptions import DataValidationError, InvalidLicensePlateError


class Vehicle(ABC):
    """Kelas induk abstrak yang mendefinisikan kontrak untuk semua kendaraan."""

    MAX_DAILY_RATE: float = 100_000_000.0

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
        if not isinstance(vehicle_id, str) or not vehicle_id.strip():
            raise DataValidationError("vehicle_id", "ID kendaraan tidak boleh kosong.")
        if not isinstance(brand, str) or not brand.strip():
            raise DataValidationError("brand", "Merek kendaraan tidak boleh kosong.")
        if not isinstance(model, str) or not model.strip():
            raise DataValidationError("model", "Model kendaraan tidak boleh kosong.")

        if not self.validate_license_plate(license_plate):
            raise InvalidLicensePlateError(license_plate)

        if (
            isinstance(daily_rate, bool)
            or not isinstance(daily_rate, (int, float))
            or not math.isfinite(daily_rate)
            or daily_rate <= 0
            or daily_rate > self.MAX_DAILY_RATE
        ):
            raise DataValidationError(
                "daily_rate",
                f"Tarif harian harus di antara Rp1 hingga Rp{self.MAX_DAILY_RATE:,.0f}.",
            )

        self.vehicle_id: str = vehicle_id.strip().upper()
        self.brand: str = brand.strip()
        self.model: str = model.strip()
        self.license_plate: str = license_plate.strip().upper()
        self.daily_rate: float = float(daily_rate)
        self.__mileage: float = 0.0
        self.mileage = mileage  # Lewat setter agar langsung tervalidasi
        self.is_available: bool = bool(is_available)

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
        """Setter tervalidasi untuk jarak tempuh; menolak non-finite, negatif, atau mundur."""
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise DataValidationError(
                "mileage", "Jarak tempuh harus berupa angka valid (finite)."
            )
        if value < 0:
            raise DataValidationError(
                "mileage", "Jarak tempuh (mileage) tidak boleh bernilai negatif."
            )
        if value < self.__mileage:
            raise DataValidationError(
                "mileage",
                f"Jarak tempuh baru ({value:,.1f} km) tidak boleh lebih kecil "
                f"dari jarak tempuh saat ini ({self.__mileage:,.1f} km).",
            )
        self.__mileage = float(value)

    @abstractmethod
    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung total biaya sewa kendaraan berdasarkan durasi hari."""
        pass

    @abstractmethod
    def get_energy_efficiency(self) -> str:
        """Mengembalikan informasi efisiensi energi kendaraan."""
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