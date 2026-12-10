"""Paket exceptions untuk penanganan kesalahan domain SmartFleet."""

from exceptions.custom_exceptions import (
    DriverUnavailableError,
    EntityNotFoundError,
    InsufficientDepositError,
    InvalidLicensePlateError,
    InvalidRentalDurationError,
    SmartFleetError,
    VehicleUnavailableError,
)

__all__ = [
    "SmartFleetError",
    "VehicleUnavailableError",
    "DriverUnavailableError",
    "InsufficientDepositError",
    "InvalidRentalDurationError",
    "InvalidLicensePlateError",
    "EntityNotFoundError",
]