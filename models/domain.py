"""Modul kelas domain konkret, relasi Composition, dan Aggregation SmartFleet."""

from __future__ import annotations

import math
import re
from typing import Any

from exceptions.custom_exceptions import DataValidationError, InvalidRentalDurationError
from models.base import Vehicle


def _validate_positive_number(value: float, field_name: str) -> float:
    """Memastikan masukan numerik bernilai finite dan lebih besar dari 0."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise DataValidationError(
            field_name, f"Nilai '{field_name}' harus lebih besar dari 0."
        )
    return float(value)


def _validate_non_empty_text(value: str, field_name: str) -> str:
    """Memastikan masukan teks tidak kosong atau hanya berisi spasi."""
    if not isinstance(value, str) or not value.strip():
        raise DataValidationError(
            field_name, f"Kolom '{field_name}' tidak boleh kosong."
        )
    return value.strip()


class EngineSpec:
    """Komponen spesifikasi mesin internal untuk FuelVehicle (Composition)."""

    def __init__(
        self,
        fuel_type: str,
        engine_cc: int,
        fuel_efficiency_kml: float,
    ) -> None:
        self.fuel_type: str = _validate_non_empty_text(fuel_type, "fuel_type")
        validated_cc = _validate_positive_number(engine_cc, "engine_cc")
        if validated_cc > 20_000:
            raise DataValidationError(
                "engine_cc", "Kapasitas mesin tidak wajar (maksimal 20.000 cc)."
            )
        self.engine_cc: int = int(validated_cc)
        self.fuel_efficiency_kml: float = _validate_positive_number(
            fuel_efficiency_kml, "fuel_efficiency_kml"
        )

    def get_spec_summary(self) -> str:
        """Mengembalikan ringkasan spesifikasi mesin."""
        return (
            f"Mesin {self.engine_cc} cc ({self.fuel_type}) | "
            f"Efisiensi {self.fuel_efficiency_kml:.1f} km/liter"
        )

    def to_dict(self) -> dict[str, Any]:
        """Mengonversi spesifikasi mesin menjadi dictionary."""
        return {
            "fuel_type": self.fuel_type,
            "engine_cc": self.engine_cc,
            "fuel_efficiency_kml": self.fuel_efficiency_kml,
        }


class BatteryPack:
    """Komponen paket baterai internal untuk ElectricVehicle (Composition)."""

    def __init__(
        self,
        capacity_kwh: float,
        range_km: int,
        charging_time_hrs: float,
    ) -> None:
        self.capacity_kwh: float = _validate_positive_number(
            capacity_kwh, "capacity_kwh"
        )
        validated_range = _validate_positive_number(range_km, "range_km")
        self.range_km: int = int(validated_range)
        self.charging_time_hrs: float = _validate_positive_number(
            charging_time_hrs, "charging_time_hrs"
        )

    def get_spec_summary(self) -> str:
        """Mengembalikan ringkasan spesifikasi paket baterai."""
        return (
            f"Baterai {self.capacity_kwh:.1f} kWh | "
            f"Jarak Tempuh {self.range_km} km | "
            f"Pengisian {self.charging_time_hrs:.1f} jam"
        )

    def to_dict(self) -> dict[str, Any]:
        """Mengonversi spesifikasi baterai menjadi dictionary."""
        return {
            "capacity_kwh": self.capacity_kwh,
            "range_km": self.range_km,
            "charging_time_hrs": self.charging_time_hrs,
        }


class FuelVehicle(Vehicle):
    """Representasi kendaraan BBM dengan relasi Composition ke EngineSpec."""

    EMISSION_FEE_PER_DAY: float = 25_000.0

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        daily_rate: float,
        fuel_type: str,
        engine_cc: int,
        fuel_efficiency_kml: float,
        mileage: float = 0.0,
        is_available: bool = True,
    ) -> None:
        super().__init__(
            vehicle_id=vehicle_id,
            brand=brand,
            model=model,
            license_plate=license_plate,
            daily_rate=daily_rate,
            mileage=mileage,
            is_available=is_available,
        )
        self.engine: EngineSpec = EngineSpec(
            fuel_type=fuel_type,
            engine_cc=engine_cc,
            fuel_efficiency_kml=fuel_efficiency_kml,
        )

    @classmethod
    def create_luxury_fleet(
        cls,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        mileage: float = 0.0,
    ) -> FuelVehicle:
        """Factory method untuk membuat unit armada BBM kelas mewah siap pakai."""
        return cls(
            vehicle_id=vehicle_id,
            brand=brand,
            model=model,
            license_plate=license_plate,
            daily_rate=1_500_000.0,
            fuel_type="Pertamax Turbo",
            engine_cc=3000,
            fuel_efficiency_kml=9.5,
            mileage=mileage,
        )

    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung biaya sewa kendaraan BBM ditambah biaya perawatan/emisi."""
        if isinstance(days, bool) or not isinstance(days, int) or days < 1:
            raise InvalidRentalDurationError(int(days) if isinstance(days, int) else 0)
        base_fee = self.daily_rate * days
        emission_surcharge = self.EMISSION_FEE_PER_DAY * days
        return base_fee + emission_surcharge

    def get_energy_efficiency(self) -> str:
        """Mengembalikan efisiensi bahan bakar dari komponen EngineSpec."""
        return (
            f"{self.engine.fuel_efficiency_kml:.1f} km/liter "
            f"({self.engine.fuel_type}, {self.engine.engine_cc} cc)"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialisasi objek FuelVehicle ke dictionary."""
        return {
            "vehicle_type": "FuelVehicle",
            "vehicle_id": self.vehicle_id,
            "brand": self.brand,
            "model": self.model,
            "license_plate": self.license_plate,
            "daily_rate": self.daily_rate,
            "mileage": self.mileage,
            "is_available": self.is_available,
            "engine": self.engine.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FuelVehicle:
        """Deserialisasi dictionary JSON menjadi objek FuelVehicle."""
        engine_data = data["engine"]
        return cls(
            vehicle_id=data["vehicle_id"],
            brand=data["brand"],
            model=data["model"],
            license_plate=data["license_plate"],
            daily_rate=float(data["daily_rate"]),
            fuel_type=engine_data["fuel_type"],
            engine_cc=int(engine_data["engine_cc"]),
            fuel_efficiency_kml=float(engine_data["fuel_efficiency_kml"]),
            mileage=float(data.get("mileage", 0.0)),
            is_available=bool(data.get("is_available", True)),
        )


class ElectricVehicle(Vehicle):
    """Representasi kendaraan listrik dengan relasi Composition ke BatteryPack."""

    ECO_DISCOUNT_RATE: float = 0.10

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        daily_rate: float,
        battery_capacity_kwh: float,
        range_km: int,
        charging_time_hrs: float,
        mileage: float = 0.0,
        is_available: bool = True,
    ) -> None:
        super().__init__(
            vehicle_id=vehicle_id,
            brand=brand,
            model=model,
            license_plate=license_plate,
            daily_rate=daily_rate,
            mileage=mileage,
            is_available=is_available,
        )
        self.battery: BatteryPack = BatteryPack(
            capacity_kwh=battery_capacity_kwh,
            range_km=range_km,
            charging_time_hrs=charging_time_hrs,
        )

    @classmethod
    def create_luxury_fleet(
        cls,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        mileage: float = 0.0,
    ) -> ElectricVehicle:
        """Factory method untuk membuat unit armada listrik kelas mewah siap pakai."""
        return cls(
            vehicle_id=vehicle_id,
            brand=brand,
            model=model,
            license_plate=license_plate,
            daily_rate=2_000_000.0,
            battery_capacity_kwh=100.0,
            range_km=600,
            charging_time_hrs=4.5,
            mileage=mileage,
        )

    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung biaya sewa kendaraan listrik dengan diskon ramah lingkungan 10%."""
        if isinstance(days, bool) or not isinstance(days, int) or days < 1:
            raise InvalidRentalDurationError(int(days) if isinstance(days, int) else 0)
        base_fee = self.daily_rate * days
        discount = base_fee * self.ECO_DISCOUNT_RATE
        return base_fee - discount

    def get_energy_efficiency(self) -> str:
        """Mengembalikan efisiensi daya baterai dari komponen BatteryPack."""
        km_per_kwh = (
            self.battery.range_km / self.battery.capacity_kwh
            if self.battery.capacity_kwh > 0
            else 0.0
        )
        return f"{km_per_kwh:.2f} km/kWh ({self.battery.get_spec_summary()})"

    def to_dict(self) -> dict[str, Any]:
        """Serialisasi objek ElectricVehicle ke dictionary."""
        return {
            "vehicle_type": "ElectricVehicle",
            "vehicle_id": self.vehicle_id,
            "brand": self.brand,
            "model": self.model,
            "license_plate": self.license_plate,
            "daily_rate": self.daily_rate,
            "mileage": self.mileage,
            "is_available": self.is_available,
            "battery": self.battery.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ElectricVehicle:
        """Deserialisasi dictionary JSON menjadi objek ElectricVehicle."""
        battery_data = data["battery"]
        return cls(
            vehicle_id=data["vehicle_id"],
            brand=data["brand"],
            model=data["model"],
            license_plate=data["license_plate"],
            daily_rate=float(data["daily_rate"]),
            battery_capacity_kwh=float(battery_data["capacity_kwh"]),
            range_km=int(battery_data["range_km"]),
            charging_time_hrs=float(battery_data["charging_time_hrs"]),
            mileage=float(data.get("mileage", 0.0)),
            is_available=bool(data.get("is_available", True)),
        )


class Customer:
    """Representasi pelanggan penyewa kendaraan (entitas independen)."""

    PHONE_PATTERN: str = r"^\+?\d{9,15}$"

    def __init__(
        self,
        customer_id: str,
        name: str,
        phone: str,
        deposit_balance: float = 0.0,
    ) -> None:
        self.customer_id: str = _validate_non_empty_text(
            customer_id, "customer_id"
        ).upper()
        self.name: str = _validate_non_empty_text(name, "name")

        cleaned_phone = re.sub(r"[\s-]+", "", _validate_non_empty_text(phone, "phone"))
        if not re.match(self.PHONE_PATTERN, cleaned_phone):
            raise DataValidationError(
                "phone",
                f"Nomor telepon '{phone}' tidak valid (gunakan 9-15 digit angka).",
            )
        self.phone: str = cleaned_phone

        self.__deposit_balance: float = 0.0
        self.deposit_balance = deposit_balance  # Lewat setter agar tervalidasi

    @property
    def deposit_balance(self) -> float:
        """Getter untuk membaca saldo deposit pelanggan."""
        return self.__deposit_balance

    @deposit_balance.setter
    def deposit_balance(self, amount: float) -> None:
        """Setter tervalidasi untuk saldo deposit; menolak non-finite atau negatif."""
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(amount)
        ):
            raise DataValidationError(
                "deposit_balance", "Saldo deposit harus berupa angka valid (finite)."
            )
        if amount < 0:
            raise DataValidationError(
                "deposit_balance", "Saldo deposit tidak boleh bernilai negatif."
            )
        self.__deposit_balance = float(amount)

    def add_deposit(self, amount: float) -> None:
        """Menambahkan saldo deposit pelanggan dengan validasi nominal positif."""
        validated_amount = _validate_positive_number(amount, "deposit_amount")
        self.__deposit_balance += validated_amount

    def to_dict(self) -> dict[str, Any]:
        """Serialisasi objek Customer ke dictionary."""
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "phone": self.phone,
            "deposit_balance": self.deposit_balance,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Customer:
        """Deserialisasi dictionary JSON menjadi objek Customer."""
        return cls(
            customer_id=data["customer_id"],
            name=data["name"],
            phone=data["phone"],
            deposit_balance=float(data.get("deposit_balance", 0.0)),
        )

    def __str__(self) -> str:
        return (
            f"[{self.customer_id}] {self.name} ({self.phone}) | "
            f"Deposit: Rp{self.deposit_balance:,.0f}"
        )


class Driver:
    """Representasi sopir armada (entitas independen)."""

    LICENSE_PATTERN: str = r"^[A-Z0-9-]{6,20}$"

    def __init__(
        self,
        driver_id: str,
        name: str,
        license_number: str,
        is_available: bool = True,
    ) -> None:
        self.driver_id: str = _validate_non_empty_text(driver_id, "driver_id").upper()
        self.name: str = _validate_non_empty_text(name, "name")

        cleaned_license = _validate_non_empty_text(
            license_number, "license_number"
        ).upper()
        if not re.match(self.LICENSE_PATTERN, cleaned_license):
            raise DataValidationError(
                "license_number",
                f"Nomor SIM '{license_number}' tidak valid (6-20 karakter alfanumerik).",
            )
        self.license_number: str = cleaned_license
        self.is_available: bool = bool(is_available)

    def toggle_availability(self) -> None:
        """Mengubah status ketersediaan sopir."""
        self.is_available = not self.is_available

    def to_dict(self) -> dict[str, Any]:
        """Serialisasi objek Driver ke dictionary."""
        return {
            "driver_id": self.driver_id,
            "name": self.name,
            "license_number": self.license_number,
            "is_available": self.is_available,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Driver:
        """Deserialisasi dictionary JSON menjadi objek Driver."""
        return cls(
            driver_id=data["driver_id"],
            name=data["name"],
            license_number=data["license_number"],
            is_available=bool(data.get("is_available", True)),
        )

    def __str__(self) -> str:
        status = "Tersedia" if self.is_available else "Sedang Bertugas"
        return (
            f"[{self.driver_id}] {self.name} (SIM: {self.license_number}) | "
            f"{status}"
        )


class RentalBooking:
    """Representasi transaksi pemesanan yang mengagregasikan Customer, Driver, dan Vehicle."""

    MAX_RENTAL_DAYS: int = 30

    def __init__(
        self,
        booking_id: str,
        customer: Customer,
        driver: Driver,
        vehicle: Vehicle,
        days: int,
        is_active: bool = True,
    ) -> None:
        self.booking_id: str = _validate_non_empty_text(
            booking_id, "booking_id"
        ).upper()

        if (
            isinstance(days, bool)
            or not isinstance(days, int)
            or not (1 <= days <= self.MAX_RENTAL_DAYS)
        ):
            raise InvalidRentalDurationError(
                int(days) if isinstance(days, int) and not isinstance(days, bool) else 0,
                self.MAX_RENTAL_DAYS,
            )

        self.customer: Customer = customer
        self.driver: Driver = driver
        self.vehicle: Vehicle = vehicle
        self.days: int = days
        self.is_active: bool = bool(is_active)
        self.total_fee: float = self.calculate_total()

    def calculate_total(self) -> float:
        """Menghitung total biaya sewa melalui metode polimorfik Vehicle."""
        return self.vehicle.calculate_rental_fee(self.days)

    def to_dict(self) -> dict[str, Any]:
        """Serialisasi objek RentalBooking ke dictionary berbasis ID referensi."""
        return {
            "booking_id": self.booking_id,
            "customer_id": self.customer.customer_id,
            "driver_id": self.driver.driver_id,
            "vehicle_id": self.vehicle.vehicle_id,
            "days": self.days,
            "is_active": self.is_active,
            "total_fee": self.total_fee,
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
        customers_map: dict[str, Customer],
        drivers_map: dict[str, Driver],
        vehicles_map: dict[str, Vehicle],
    ) -> RentalBooking:
        """Deserialisasi dictionary JSON menjadi objek RentalBooking dengan referensi utuh."""
        customer = customers_map[data["customer_id"]]
        driver = drivers_map[data["driver_id"]]
        vehicle = vehicles_map[data["vehicle_id"]]
        return cls(
            booking_id=data["booking_id"],
            customer=customer,
            driver=driver,
            vehicle=vehicle,
            days=int(data["days"]),
            is_active=bool(data.get("is_active", True)),
        )

    def get_booking_summary(self) -> str:
        """Mengembalikan ringkasan lengkap data pemesanan."""
        status = "Aktif" if self.is_active else "Selesai"
        return (
            f"[{self.booking_id}] ({status}) Penyewa: {self.customer.name} | "
            f"Sopir: {self.driver.name} | "
            f"Kendaraan: {self.vehicle.brand} {self.vehicle.model} "
            f"({self.vehicle.license_plate}) | "
            f"{self.days} hari | Total: Rp{self.total_fee:,.0f}"
        )

    def __str__(self) -> str:
        return self.get_booking_summary()