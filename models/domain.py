"""Modul kelas domain konkret, relasi Composition, dan Aggregation SmartFleet."""

from __future__ import annotations

from models.base import Vehicle


class EngineSpec:
    """Komponen spesifikasi mesin internal untuk FuelVehicle (Composition)."""

    def __init__(
        self,
        fuel_type: str,
        engine_cc: int,
        fuel_efficiency_kml: float,
    ) -> None:
        self.fuel_type: str = fuel_type
        self.engine_cc: int = engine_cc
        self.fuel_efficiency_kml: float = fuel_efficiency_kml

    def get_spec_summary(self) -> str:
        """Mengembalikan ringkasan spesifikasi mesin."""
        return (
            f"Mesin {self.engine_cc} cc ({self.fuel_type}) | "
            f"Efisiensi {self.fuel_efficiency_kml:.1f} km/liter"
        )


class BatteryPack:
    """Komponen paket baterai internal untuk ElectricVehicle (Composition)."""

    def __init__(
        self,
        capacity_kwh: float,
        range_km: int,
        charging_time_hrs: float,
    ) -> None:
        self.capacity_kwh: float = capacity_kwh
        self.range_km: int = range_km
        self.charging_time_hrs: float = charging_time_hrs

    def get_spec_summary(self) -> str:
        """Mengembalikan ringkasan spesifikasi paket baterai."""
        return (
            f"Baterai {self.capacity_kwh:.1f} kWh | "
            f"Jarak Tempuh {self.range_km} km | "
            f"Pengisian {self.charging_time_hrs:.1f} jam"
        )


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
        # Relasi Composition: EngineSpec dibuat langsung di dalam konstruktor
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
        base_fee = self.daily_rate * days
        emission_surcharge = self.EMISSION_FEE_PER_DAY * days
        return base_fee + emission_surcharge

    def get_energy_efficiency(self) -> str:
        """Mengembalikan efisiensi bahan bakar dari komponen EngineSpec."""
        return (
            f"{self.engine.fuel_efficiency_kml:.1f} km/liter "
            f"({self.engine.fuel_type}, {self.engine.engine_cc} cc)"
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
        # Relasi Composition: BatteryPack dibuat langsung di dalam konstruktor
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


class Customer:
    """Representasi pelanggan penyewa kendaraan (entitas independen)."""

    def __init__(
        self,
        customer_id: str,
        name: str,
        phone: str,
        deposit_balance: float = 0.0,
    ) -> None:
        self.customer_id: str = customer_id
        self.name: str = name
        self.phone: str = phone
        self.__deposit_balance: float = 0.0
        self.deposit_balance = deposit_balance  # Lewat setter agar tervalidasi

    @property
    def deposit_balance(self) -> float:
        """Getter untuk membaca saldo deposit pelanggan."""
        return self.__deposit_balance

    @deposit_balance.setter
    def deposit_balance(self, amount: float) -> None:
        """Setter tervalidasi untuk saldo deposit; menolak nilai negatif."""
        if amount < 0:
            raise ValueError("Saldo deposit tidak boleh bernilai negatif.")
        self.__deposit_balance = float(amount)

    def add_deposit(self, amount: float) -> None:
        """Menambahkan saldo deposit pelanggan dengan validasi nominal positif."""
        if amount <= 0:
            raise ValueError("Nominal penambahan deposit harus lebih dari 0.")
        self.__deposit_balance += float(amount)

    def __str__(self) -> str:
        return (
            f"[{self.customer_id}] {self.name} ({self.phone}) | "
            f"Deposit: Rp{self.deposit_balance:,.0f}"
        )


class Driver:
    """Representasi sopir armada (entitas independen)."""

    def __init__(
        self,
        driver_id: str,
        name: str,
        license_number: str,
        is_available: bool = True,
    ) -> None:
        self.driver_id: str = driver_id
        self.name: str = name
        self.license_number: str = license_number
        self.is_available: bool = is_available

    def toggle_availability(self) -> None:
        """Mengubah status ketersediaan sopir."""
        self.is_available = not self.is_available

    def __str__(self) -> str:
        status = "Tersedia" if self.is_available else "Sedang Bertugas"
        return (
            f"[{self.driver_id}] {self.name} (SIM: {self.license_number}) | "
            f"{status}"
        )


class RentalBooking:
    """Representasi transaksi pemesanan yang mengagregasikan Customer, Driver, dan Vehicle."""

    def __init__(
        self,
        booking_id: str,
        customer: Customer,
        driver: Driver,
        vehicle: Vehicle,
        days: int,
    ) -> None:
        # Relasi Aggregation: menerima referensi objek yang dibuat di luar kelas
        self.booking_id: str = booking_id
        self.customer: Customer = customer
        self.driver: Driver = driver
        self.vehicle: Vehicle = vehicle
        self.days: int = days
        self.total_fee: float = self.calculate_total()

    def calculate_total(self) -> float:
        """Menghitung total biaya sewa melalui metode polimorfik Vehicle."""
        return self.vehicle.calculate_rental_fee(self.days)

    def get_booking_summary(self) -> str:
        """Mengembalikan ringkasan lengkap data pemesanan."""
        return (
            f"[{self.booking_id}] Penyewa: {self.customer.name} | "
            f"Sopir: {self.driver.name} | "
            f"Kendaraan: {self.vehicle.brand} {self.vehicle.model} "
            f"({self.vehicle.license_plate}) | "
            f"{self.days} hari | Total: Rp{self.total_fee:,.0f}"
        )

    def __str__(self) -> str:
        return self.get_booking_summary()