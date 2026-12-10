"""Modul persistensi data berbasis JSON dan pathlib.Path untuk SmartFleet."""

import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import SmartFleetError
from models.base import Vehicle
from models.domain import (
    Customer,
    Driver,
    ElectricVehicle,
    FuelVehicle,
    RentalBooking,
)


class StorageManager:
    """Pengelola penyimpanan dan pemuatan objek SmartFleet ke berkas JSON."""

    DEFAULT_FILE_PATH: Path = (
        Path(__file__).resolve().parent.parent / "data" / "app_data.json"
    )

    def __init__(self, file_path: Path | str | None = None) -> None:
        self.file_path: Path = (
            Path(file_path) if file_path is not None else self.DEFAULT_FILE_PATH
        )

    def save_data(
        self,
        vehicles: list[Vehicle],
        customers: list[Customer],
        drivers: list[Driver],
        bookings: list[RentalBooking],
    ) -> None:
        """Menyerialisasi seluruh daftar objek domain ke berkas JSON."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        payload: dict[str, Any] = {
            "vehicles": [vehicle.to_dict() for vehicle in vehicles],
            "customers": [customer.to_dict() for customer in customers],
            "drivers": [driver.to_dict() for driver in drivers],
            "bookings": [booking.to_dict() for booking in bookings],
        }

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=4, ensure_ascii=False)

    def load_data(
        self,
    ) -> tuple[list[Vehicle], list[Customer], list[Driver], list[RentalBooking]]:
        """Memuat berkas JSON dan merekonstruksi seluruh objek domain."""
        if not self.file_path.exists():
            return [], [], [], []

        raw_text = self.file_path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return [], [], [], []

        try:
            payload: dict[str, Any] = json.loads(raw_text)
            if not isinstance(payload, dict):
                raise SmartFleetError("Struktur root berkas JSON harus berupa objek.")

            vehicles: list[Vehicle] = []
            for item in payload.get("vehicles", []):
                vehicle_type = item.get("vehicle_type")
                if vehicle_type == "FuelVehicle":
                    vehicles.append(FuelVehicle.from_dict(item))
                elif vehicle_type == "ElectricVehicle":
                    vehicles.append(ElectricVehicle.from_dict(item))
                else:
                    raise SmartFleetError(
                        f"Tipe kendaraan tidak dikenal di JSON: {vehicle_type}"
                    )

            customers: list[Customer] = [
                Customer.from_dict(item) for item in payload.get("customers", [])
            ]
            drivers: list[Driver] = [
                Driver.from_dict(item) for item in payload.get("drivers", [])
            ]

            vehicles_map = {v.vehicle_id: v for v in vehicles}
            customers_map = {c.customer_id: c for c in customers}
            drivers_map = {d.driver_id: d for d in drivers}

            bookings: list[RentalBooking] = [
                RentalBooking.from_dict(item, customers_map, drivers_map, vehicles_map)
                for item in payload.get("bookings", [])
            ]
        except json.JSONDecodeError as err:
            raise SmartFleetError(
                f"Berkas penyimpanan JSON rusak pada baris {err.lineno}: {err.msg}"
            ) from err
        except KeyError as err:
            raise SmartFleetError(
                f"Berkas penyimpanan JSON kehilangan atribut wajib: {err}"
            ) from err

        return vehicles, customers, drivers, bookings