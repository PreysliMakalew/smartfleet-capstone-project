"""Rangkaian Unit Test dan Integration Test untuk sistem SmartFleet."""

from pathlib import Path
import tempfile
import unittest

from exceptions import (
    DataValidationError,
    InsufficientDepositError,
    InvalidLicensePlateError,
    InvalidRentalDurationError,
    SmartFleetError,
    VehicleUnavailableError,
)
from main import SmartFleetApp
from models import (
    Customer,
    Driver,
    ElectricVehicle,
    FleetRentalService,
    FuelVehicle,
)
from storage.persistence import StorageManager


class TestDomainModels(unittest.TestCase):
    """Pengujian unit untuk kelas entitas, enkapsulasi, dan polimorfisme."""

    def test_fuel_vehicle_rental_fee_with_surcharge(self) -> None:
        """Memastikan tarif FuelVehicle menghitung biaya dasar plus emisi."""
        car = FuelVehicle(
            "V01", "Toyota", "Innova", "DB 1234 AA", 500_000, "Pertamax", 2000, 14.0
        )
        # (500.000 * 3) + (25.000 * 3) = 1.575.000
        self.assertEqual(car.calculate_rental_fee(3), 1_575_000.0)

    def test_electric_vehicle_rental_fee_with_eco_discount(self) -> None:
        """Memastikan tarif ElectricVehicle menerapkan diskon 10%."""
        ev = ElectricVehicle.create_luxury_fleet(
            "V02", "Hyundai", "Ioniq 6", "DB 5678 EV"
        )
        # (2.000.000 * 2) - 10% = 3.600.000
        self.assertEqual(ev.calculate_rental_fee(2), 3_600_000.0)

    def test_vehicle_mileage_setter_blocks_rollback(self) -> None:
        """Memastikan odometer tidak dapat dikurangi atau bernilai negatif."""
        car = FuelVehicle(
            "V01", "Honda", "Civic", "DB 4321 BB", 600_000, "Pertamax", 1500, 15.0,
            mileage=1200.0,
        )
        with self.assertRaises(DataValidationError):
            car.mileage = -50.0
        with self.assertRaises(DataValidationError):
            car.mileage = 1100.0

    def test_customer_deposit_and_top_up(self) -> None:
        """Memastikan penambahan saldo deposit pelanggan terhitung akurat."""
        customer = Customer("C01", "Preysli Makalew", "081234567890", 1_000_000)
        customer.add_deposit(500_000)
        self.assertEqual(customer.deposit_balance, 1_500_000.0)


class TestValidatorsAndExceptions(unittest.TestCase):
    """Pengujian unit untuk validasi batas input dan hirarki eksepsi."""

    def test_invalid_license_plate_raises_error(self) -> None:
        """Memastikan format plat nomor keliru memicu InvalidLicensePlateError."""
        with self.assertRaises(InvalidLicensePlateError):
            ElectricVehicle.create_luxury_fleet("V03", "BYD", "Seal", "PLAT-SALAH")

    def test_edge_cases_rejected_by_validators(self) -> None:
        """Memastikan input kosong, NaN, telepon huruf, dan bool ditolak."""
        with self.assertRaises(DataValidationError):
            Customer("   ", "Andi", "081234567890")
        with self.assertRaises(DataValidationError):
            Customer("C02", "Andi", "bukan-angka")
        with self.assertRaises(DataValidationError):
            FuelVehicle(
                "V04", "Toyota", "Avanza", "DB 1111 CC", float("nan"),
                "Pertalite", 1500, 13.0,
            )

    def test_custom_exceptions_inherit_base_error(self) -> None:
        """Memastikan seluruh eksepsi domain mewarisi SmartFleetError."""
        self.assertTrue(issubclass(DataValidationError, SmartFleetError))
        self.assertTrue(issubclass(InsufficientDepositError, SmartFleetError))
        self.assertTrue(issubclass(VehicleUnavailableError, SmartFleetError))


class TestFleetIntegration(unittest.TestCase):
    """Pengujian integrasi antar Service, Persistence JSON, dan SmartFleetApp."""

    def setUp(self) -> None:
        """Menyiapkan direktori sementara dan data awal sebelum setiap tes."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.json_path = Path(self.temp_dir.name) / "test_fleet.json"
        self.storage = StorageManager(self.json_path)
        self.service = FleetRentalService(self.storage)

        self.vehicle = ElectricVehicle.create_luxury_fleet(
            "V01", "Hyundai", "Ioniq 6", "DB 5678 EV", mileage=1000.0
        )
        self.customer = Customer("C01", "Preysli Makalew", "081234567890", 5_000_000)
        self.driver = Driver("D01", "Budi Santoso", "SIM-A-202601")

        self.service.register_vehicle(self.vehicle)
        self.service.register_customer(self.customer)
        self.service.register_driver(self.driver)

    def tearDown(self) -> None:
        """Membersihkan direktori sementara setelah setiap tes selesai."""
        self.temp_dir.cleanup()

    def test_end_to_end_booking_persistence_and_return(self) -> None:
        """Menguji alur sewa, pemulihan dari JSON, hingga pengembalian unit."""
        booking = self.service.create_booking("B01", "C01", "D01", "V01", 2)
        self.assertEqual(booking.total_fee, 3_600_000.0)
        self.assertEqual(self.customer.deposit_balance, 1_400_000.0)
        self.assertFalse(self.vehicle.is_available)

        # Muat ulang dari JSON menggunakan instance service baru
        reloaded_service = FleetRentalService(StorageManager(self.json_path))
        reloaded_vehicle = reloaded_service.get_vehicle("V01")
        self.assertFalse(reloaded_vehicle.is_available)

        # Selesaikan penyewaan dan cek pembaruan odometer
        reloaded_service.complete_booking("B01", 150.5)
        final_vehicle = reloaded_service.get_vehicle("V01")
        self.assertTrue(final_vehicle.is_available)
        self.assertEqual(final_vehicle.mileage, 1150.5)

    def test_failed_booking_keeps_state_consistent(self) -> None:
        """Memastikan transaksi gagal tidak mengubah saldo maupun status unit."""
        with self.assertRaises(InvalidRentalDurationError):
            self.service.create_booking("B02", "C01", "D01", "V01", True)  # type: ignore[arg-type]

        with self.assertRaises(InsufficientDepositError):
            # 3 hari EV = Rp5.400.000 > deposit Rp5.000.000
            self.service.create_booking("B02", "C01", "D01", "V01", 3)

        self.assertEqual(self.customer.deposit_balance, 5_000_000.0)
        self.assertTrue(self.vehicle.is_available)
        self.assertTrue(self.driver.is_available)

    def test_app_safe_execution_logs_audit_entries(self) -> None:
        """Memastikan SmartFleetApp menangani error input dan mencatat audit log."""
        app = SmartFleetApp(self.service)
        failed_booking = app.execute_booking_safely("B03", "C01", "D01", "V01", "dua")
        self.assertIsNone(failed_booking)
        self.assertEqual(len(self.service.transaction_logs), 2)
        self.assertIn("[FAILED]", self.service.transaction_logs[0])
        self.assertIn("[CLOSED]", self.service.transaction_logs[1])


if __name__ == "__main__":
    unittest.main()