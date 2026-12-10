"""Modul kelas domain konkret untuk sistem SmartFleet."""

from models.base import Vehicle


class FuelVehicle(Vehicle):
    """Representasi kendaraan berbahan bakar konvensional (BBM)."""

    EMISSION_FEE_PER_DAY: float = 25_000.0

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        license_plate: str,
        daily_rate: float,
        fuel_type: str,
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
        self.fuel_type: str = fuel_type
        self.fuel_efficiency_kml: float = fuel_efficiency_kml

    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung biaya sewa kendaraan BBM ditambah biaya perawatan/emisi."""
        base_fee = self.daily_rate * days
        emission_surcharge = self.EMISSION_FEE_PER_DAY * days
        return base_fee + emission_surcharge

    def get_energy_efficiency(self) -> str:
        """Mengembalikan efisiensi konsumsi bahan bakar dalam km/liter."""
        return f"{self.fuel_efficiency_kml:.1f} km/liter ({self.fuel_type})"


class ElectricVehicle(Vehicle):
    """Representasi kendaraan listrik berbasis baterai (EV)."""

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
        self.battery_capacity_kwh: float = battery_capacity_kwh
        self.range_km: int = range_km

    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung biaya sewa kendaraan listrik dengan diskon ramah lingkungan 10%."""
        base_fee = self.daily_rate * days
        discount = base_fee * self.ECO_DISCOUNT_RATE
        return base_fee - discount

    def get_energy_efficiency(self) -> str:
        """Mengembalikan efisiensi daya baterai dalam km/kWh."""
        km_per_kwh = (
            self.range_km / self.battery_capacity_kwh
            if self.battery_capacity_kwh > 0
            else 0.0
        )
        return (
            f"{km_per_kwh:.2f} km/kWh "
            f"(Baterai {self.battery_capacity_kwh:.1f} kWh, jarak {self.range_km} km)"
        )