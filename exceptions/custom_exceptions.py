"""Modul hirarki Custom Exception untuk sistem SmartFleet."""


class SmartFleetError(Exception):
    """Kelas induk untuk seluruh eksepsi spesifik domain SmartFleet."""

    def __init__(
        self, message: str = "Terjadi kesalahan pada sistem SmartFleet."
    ) -> None:
        self.message: str = message
        super().__init__(self.message)


class VehicleUnavailableError(SmartFleetError):
    """Dipicu ketika kendaraan yang dipilih sedang disewa atau tidak tersedia."""

    def __init__(self, vehicle_id: str, license_plate: str = "") -> None:
        self.vehicle_id: str = vehicle_id
        self.license_plate: str = license_plate
        plate_info = f" ({license_plate})" if license_plate else ""
        super().__init__(
            f"Kendaraan [{vehicle_id}]{plate_info} sedang tidak tersedia untuk disewa."
        )


class DriverUnavailableError(SmartFleetError):
    """Dipicu ketika sopir yang ditugaskan sedang bertugas pada transaksi lain."""

    def __init__(self, driver_id: str, driver_name: str = "") -> None:
        self.driver_id: str = driver_id
        self.driver_name: str = driver_name
        name_info = f" ({driver_name})" if driver_name else ""
        super().__init__(
            f"Sopir [{driver_id}]{name_info} sedang bertugas dan tidak tersedia."
        )


class InsufficientDepositError(SmartFleetError):
    """Dipicu ketika saldo deposit pelanggan tidak mencukupi biaya sewa."""

    def __init__(
        self,
        customer_name: str,
        required_amount: float,
        current_balance: float,
    ) -> None:
        self.customer_name: str = customer_name
        self.required_amount: float = required_amount
        self.current_balance: float = current_balance
        shortfall = required_amount - current_balance
        super().__init__(
            f"Saldo deposit {customer_name} tidak mencukupi. "
            f"Dibutuhkan: Rp{required_amount:,.0f}, "
            f"Saldo saat ini: Rp{current_balance:,.0f} "
            f"(Kurang: Rp{shortfall:,.0f})."
        )


class InvalidRentalDurationError(SmartFleetError):
    """Dipicu ketika durasi hari sewa tidak valid (kurang dari 1 hari atau melebihi batas)."""

    def __init__(self, days: int, max_days: int = 30) -> None:
        self.days: int = days
        self.max_days: int = max_days
        super().__init__(
            f"Durasi sewa tidak valid ({days} hari). "
            f"Durasi sewa harus antara 1 hingga {max_days} hari."
        )


class InvalidLicensePlateError(SmartFleetError):
    """Dipicu ketika format plat nomor kendaraan tidak sesuai standar."""

    def __init__(self, license_plate: str) -> None:
        self.license_plate: str = license_plate
        super().__init__(
            f"Format plat nomor tidak valid: '{license_plate}'. "
            "Gunakan format standar Indonesia (contoh: 'DB 1234 AA')."
        )


class EntityNotFoundError(SmartFleetError):
    """Dipicu ketika data entitas (kendaraan, pelanggan, sopir, atau booking) tidak ditemukan."""

    def __init__(self, entity_type: str, entity_id: str) -> None:
        self.entity_type: str = entity_type
        self.entity_id: str = entity_id
        super().__init__(
            f"Data {entity_type} dengan ID '{entity_id}' tidak ditemukan dalam sistem."
        )

class DataValidationError(SmartFleetError):
    """Dipicu ketika nilai masukan melanggar batas atau format data yang diizinkan."""

    def __init__(self, field_name: str, detail: str) -> None:
        self.field_name: str = field_name
        self.detail: str = detail
        super().__init__(f"Validasi gagal pada '{field_name}': {detail}")