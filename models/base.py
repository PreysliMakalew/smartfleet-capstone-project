"""Modul kelas induk abstrak (Base Class) untuk sistem SmartFleet."""

from abc import ABC, abstractmethod
import re
from typing import Any

from exceptions.custom_exceptions import DataValidationError, InvalidLicensePlateError
from models.validators import (
    MAX_DAILY_RATE,
    validate_finite_number,
    validate_non_empty_text,
    validate_positive_number,
)


class Vehicle(ABC):
    """Kelas induk abstrak yang mendefinisikan kontrak untuk semua kendaraan."""

    MAX_DAILY_RATE: float = MAX_DAILY_RATE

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
        self.vehicle_id: str = validate_non_empty_text(
            vehicle_id, "vehicle_id"
        ).upper()
        self.brand: str = validate_non_empty_text(brand, "brand")
        self.model: str = validate_non_empty_text(model, "model")

        if not self.validate_license_plate(license_plate):
            raise InvalidLicensePlateError(license_plate)
        self.license_plate: str = license_plate.strip().upper()

        self.daily_rate: float = validate_positive_number(
            daily_rate, "daily_rate", max_value=self.MAX_DAILY_RATE
        )
        self.__mileage: float = 0.0
        self.mileage = mileage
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
        """Setter tervalidasi untuk jarak tempuh; menolak negatif atau mundur."""
        validated_value = validate_finite_number(value, "mileage", min_value=0.0)
        if validated_value < self.__mileage:
            raise DataValidationError(
                "mileage",
                f"Jarak tempuh baru ({validated_value:,.1f} km) tidak boleh lebih "
                f"kecil dari jarak tempuh saat ini ({self.__mileage:,.1f} km).",
            )
        self.__mileage = validated_value

    @abstractmethod
    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung total biaya sewa kendaraan berdasarkan durasi hari."""

    @abstractmethod
    def get_energy_efficiency(self) -> str:
        """Mengembalikan informasi efisiensi energi kendaraan."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Mengonversi atribut kendaraan menjadi dictionary untuk serialisasi JSON."""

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