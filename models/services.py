"""Modul Service Layer untuk orkestrasi alur bisnis sistem SmartFleet."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import TypeVar

from exceptions import (
    DataValidationError,
    DriverUnavailableError,
    EntityNotFoundError,
    InsufficientDepositError,
    SmartFleetError,
    VehicleUnavailableError,
)
from models.base import Vehicle
from models.domain import Customer, Driver, RentalBooking
from models.validators import (
    MAX_RENTAL_DAYS,
    MAX_TRIP_DISTANCE_KM,
    validate_non_empty_text,
    validate_positive_number,
    validate_rental_days,
)
from storage.persistence import StorageManager

T = TypeVar("T")


class FleetRentalService:
    """Kelas pemroses utama yang mengatur transaksi dan status antarobjek SmartFleet."""

    MAX_RENTAL_DAYS: int = MAX_RENTAL_DAYS
    MAX_TRIP_DISTANCE_KM: float = MAX_TRIP_DISTANCE_KM

    def __init__(self, storage: StorageManager | None = None) -> None:
        self.storage: StorageManager = storage or StorageManager()
        self.vehicles: list[Vehicle] = []
        self.customers: list[Customer] = []
        self.drivers: list[Driver] = []
        self.bookings: list[RentalBooking] = []
        self.transaction_logs: list[str] = []
        self.load_state()

    def record_audit_log(self, status: str, action: str, detail: str) -> str:
        """Mencatat jejak audit eksekusi transaksi beserta stempel waktu."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [{status}] {action}: {detail}"
        self.transaction_logs.append(entry)
        return entry

    def load_state(self) -> None:
        """Memuat seluruh data entitas dan transaksi dari penyimpanan JSON."""
        (
            self.vehicles,
            self.customers,
            self.drivers,
            self.bookings,
        ) = self.storage.load_data()

    def save_state(self) -> None:
        """Menyimpan seluruh perubahan status objek ke penyimpanan JSON."""
        self.storage.save_data(
            vehicles=self.vehicles,
            customers=self.customers,
            drivers=self.drivers,
            bookings=self.bookings,
        )

    # --- Metode Pencarian Entitas Terpusat ---

    @staticmethod
    def _find_entity(
        items: list[T],
        key_getter: Callable[[T], str],
        entity_id: str,
        entity_label: str,
    ) -> T:
        """Mencari entitas berdasarkan ID atau memicu EntityNotFoundError."""
        for item in items:
            if key_getter(item) == entity_id:
                return item
        raise EntityNotFoundError(entity_label, entity_id)

    def get_vehicle(self, vehicle_id: str) -> Vehicle:
        """Mencari objek kendaraan berdasarkan ID."""
        return self._find_entity(
            self.vehicles, lambda v: v.vehicle_id, vehicle_id, "Kendaraan"
        )

    def get_customer(self, customer_id: str) -> Customer:
        """Mencari objek pelanggan berdasarkan ID."""
        return self._find_entity(
            self.customers, lambda c: c.customer_id, customer_id, "Pelanggan"
        )

    def get_driver(self, driver_id: str) -> Driver:
        """Mencari objek sopir berdasarkan ID."""
        return self._find_entity(
            self.drivers, lambda d: d.driver_id, driver_id, "Sopir"
        )

    def get_booking(self, booking_id: str) -> RentalBooking:
        """Mencari objek transaksi pemesanan berdasarkan ID."""
        return self._find_entity(
            self.bookings, lambda b: b.booking_id, booking_id, "Pemesanan"
        )

    # --- Metode Registrasi & Pengelolaan Master Data ---

    def register_vehicle(self, vehicle: Vehicle) -> Vehicle:
        """Mendaftarkan unit kendaraan baru dengan pengecekan duplikasi ID & plat."""
        if any(v.vehicle_id == vehicle.vehicle_id for v in self.vehicles):
            raise SmartFleetError(
                f"Kendaraan dengan ID '{vehicle.vehicle_id}' sudah terdaftar."
            )
        if any(v.license_plate == vehicle.license_plate for v in self.vehicles):
            raise DataValidationError(
                "license_plate",
                f"Plat nomor '{vehicle.license_plate}' sudah terdaftar pada unit lain.",
            )
        self.vehicles.append(vehicle)
        self.save_state()
        return vehicle

    def register_customer(self, customer: Customer) -> Customer:
        """Mendaftarkan pelanggan baru ke dalam sistem."""
        if any(c.customer_id == customer.customer_id for c in self.customers):
            raise SmartFleetError(
                f"Pelanggan dengan ID '{customer.customer_id}' sudah terdaftar."
            )
        self.customers.append(customer)
        self.save_state()
        return customer

    def register_driver(self, driver: Driver) -> Driver:
        """Mendaftarkan sopir baru dengan pengecekan duplikasi ID & nomor SIM."""
        if any(d.driver_id == driver.driver_id for d in self.drivers):
            raise SmartFleetError(
                f"Sopir dengan ID '{driver.driver_id}' sudah terdaftar."
            )
        if any(d.license_number == driver.license_number for d in self.drivers):
            raise DataValidationError(
                "license_number",
                f"Nomor SIM '{driver.license_number}' sudah terdaftar pada sopir lain.",
            )
        self.drivers.append(driver)
        self.save_state()
        return driver

    def top_up_customer_deposit(self, customer_id: str, amount: float) -> Customer:
        """Menambahkan saldo deposit pelanggan dan menyimpannya ke JSON."""
        customer = self.get_customer(customer_id)
        customer.add_deposit(amount)
        self.save_state()
        return customer

    # --- Alur Eksekusi Transaksi Bisnis Utama ---

    def create_booking(
        self,
        booking_id: str,
        customer_id: str,
        driver_id: str,
        vehicle_id: str,
        days: int,
    ) -> RentalBooking:
        """Memproses penyewaan baru dan memperbarui status entitas terkait."""
        clean_booking_id = validate_non_empty_text(booking_id, "booking_id").upper()

        if any(b.booking_id == clean_booking_id for b in self.bookings):
            raise SmartFleetError(
                f"Transaksi pemesanan dengan ID '{clean_booking_id}' sudah ada."
            )

        valid_days = validate_rental_days(days, self.MAX_RENTAL_DAYS)
        customer = self.get_customer(customer_id)
        driver = self.get_driver(driver_id)
        vehicle = self.get_vehicle(vehicle_id)

        if not vehicle.is_available:
            raise VehicleUnavailableError(vehicle.vehicle_id, vehicle.license_plate)

        if not driver.is_available:
            raise DriverUnavailableError(driver.driver_id, driver.name)

        total_fee = vehicle.calculate_rental_fee(valid_days)
        if customer.deposit_balance < total_fee:
            raise InsufficientDepositError(
                customer_name=customer.name,
                required_amount=total_fee,
                current_balance=customer.deposit_balance,
            )

        customer.deposit_balance -= total_fee
        vehicle.is_available = False
        driver.is_available = False

        booking = RentalBooking(
            booking_id=clean_booking_id,
            customer=customer,
            driver=driver,
            vehicle=vehicle,
            days=valid_days,
            is_active=True,
        )
        self.bookings.append(booking)
        self.save_state()
        return booking

    def complete_booking(
        self, booking_id: str, trip_distance_km: float
    ) -> RentalBooking:
        """Menyelesaikan transaksi sewa, 
        memperbarui odometer, dan membebaskan armada."""
        booking = self.get_booking(booking_id)

        if not booking.is_active:
            raise SmartFleetError(
                f"Transaksi [{booking_id}] sudah berstatus selesai sebelumnya."
            )

        valid_distance = validate_positive_number(
            trip_distance_km,
            "trip_distance_km",
            max_value=self.MAX_TRIP_DISTANCE_KM,
        )

        booking.vehicle.mileage += valid_distance
        booking.vehicle.is_available = True
        booking.driver.is_available = True
        booking.is_active = False

        self.save_state()
        return booking

    # --- Metode Laporan & Kueri Ringkas ---

    def list_available_vehicles(self) -> list[Vehicle]:
        """Mengembalikan daftar kendaraan yang sedang tersedia untuk disewa."""
        return [vehicle for vehicle in self.vehicles if vehicle.is_available]

    def list_active_bookings(self) -> list[RentalBooking]:
        """Mengembalikan daftar transaksi penyewaan yang masih berjalan."""
        return [booking for booking in self.bookings if booking.is_active]