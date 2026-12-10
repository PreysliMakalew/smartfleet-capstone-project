"""Modul kelas induk abstrak (Base Class) untuk sistem SmartFleet."""

from abc import ABC, abstractmethod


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
        self.vehicle_id: str = vehicle_id
        self.brand: str = brand
        self.model: str = model
        self.license_plate: str = license_plate
        self.daily_rate: float = daily_rate
        self.mileage: float = mileage
        self.is_available: bool = is_available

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

    def get_basic_info(self) -> str:
        """Mengembalikan ringkasan identitas dasar kendaraan."""
        status = "Tersedia" if self.is_available else "Sedang Disewa"
        return (
            f"[{self.vehicle_id}] {self.brand} {self.model} "
            f"({self.license_plate}) - Rp{self.daily_rate:,.0f}/hari | {status}"
        )

    def __str__(self) -> str:
        return self.get_basic_info()