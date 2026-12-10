"""Modul fungsi bantu validasi data bersama untuk sistem SmartFleet."""

import math
import re

from exceptions.custom_exceptions import DataValidationError, InvalidRentalDurationError

MAX_DAILY_RATE: float = 100_000_000.0
MAX_RENTAL_DAYS: int = 30
MAX_TRIP_DISTANCE_KM: float = 20_000.0
PHONE_PATTERN: str = r"^\+?\d{9,15}$"
LICENSE_PATTERN: str = r"^[A-Z0-9-]{6,20}$"


def validate_non_empty_text(value: str, field_name: str) -> str:
    """Memastikan masukan teks bertipe str dan tidak kosong setelah di-strip."""
    if not isinstance(value, str) or not value.strip():
        raise DataValidationError(
            field_name, f"Kolom '{field_name}' tidak boleh kosong."
        )
    return value.strip()


def validate_finite_number(
    value: float,
    field_name: str,
    min_value: float | None = None,
    max_value: float | None = None,
    inclusive_min: bool = True,
) -> float:
    """Memvalidasi angka finite (menolak bool, NaN, inf) serta batas nilainya."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise DataValidationError(
            field_name, f"Nilai '{field_name}' harus berupa angka valid (finite)."
        )

    if min_value is not None:
        if inclusive_min and value < min_value:
            raise DataValidationError(
                field_name,
                f"Nilai '{field_name}' tidak boleh kurang dari {min_value:g}.",
            )
        if not inclusive_min and value <= min_value:
            raise DataValidationError(
                field_name,
                f"Nilai '{field_name}' harus lebih besar dari {min_value:g}.",
            )

    if max_value is not None and value > max_value:
        raise DataValidationError(
            field_name,
            f"Nilai '{field_name}' tidak boleh melebihi {max_value:,.0f}.",
        )

    return float(value)


def validate_positive_number(
    value: float, field_name: str, max_value: float | None = None
) -> float:
    """Memastikan masukan numerik bernilai finite dan lebih besar dari 0."""
    return validate_finite_number(
        value=value,
        field_name=field_name,
        min_value=0.0,
        max_value=max_value,
        inclusive_min=False,
    )


def validate_rental_days(days: int, max_days: int = MAX_RENTAL_DAYS) -> int:
    """Memvalidasi durasi hari sewa agar berupa integer 1 hingga max_days."""
    if isinstance(days, bool) or not isinstance(days, int):
        raise InvalidRentalDurationError(0, max_days)
    if not (1 <= days <= max_days):
        raise InvalidRentalDurationError(days, max_days)
    return days


def validate_phone_number(phone: str) -> str:
    """Membersihkan dan memvalidasi format nomor telepon (9-15 digit angka)."""
    cleaned = re.sub(r"[\s-]+", "", validate_non_empty_text(phone, "phone"))
    if not re.match(PHONE_PATTERN, cleaned):
        raise DataValidationError(
            "phone",
            f"Nomor telepon '{phone}' tidak valid (gunakan 9-15 digit angka).",
        )
    return cleaned


def validate_driver_license(license_number: str) -> str:
    """Membersihkan dan memvalidasi format nomor SIM pengemudi."""
    cleaned = validate_non_empty_text(license_number, "license_number").upper()
    if not re.match(LICENSE_PATTERN, cleaned):
        raise DataValidationError(
            "license_number",
            f"Nomor SIM '{license_number}' tidak valid (6-20 karakter alfanumerik).",
        )
    return cleaned