"""Paket exceptions untuk penanganan kesalahan domain SmartFleet."""

from exceptions.custom_exceptions import (
    DataValidationError,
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
    "DataValidationError",
    "VehicleUnavailableError",
    "DriverUnavailableError",
    "InsufficientDepositError",
    "InvalidRentalDurationError",
    "InvalidLicensePlateError",
    "EntityNotFoundError",
]