"""Titik masuk utama (Entry Point) aplikasi SmartFleet dengan penanganan eksepsi terpadu."""

from exceptions import SmartFleetError
from models import (
    Customer,
    Driver,
    ElectricVehicle,
    FleetRentalService,
    FuelVehicle,
    RentalBooking,
)


class SmartFleetApp:
    """Pengendali antarmuka CLI dan eksekusi transaksi aman berbasis try-except-else-finally."""

    def __init__(self, service: FleetRentalService | None = None) -> None:
        self.service: FleetRentalService = service or FleetRentalService()

    def execute_booking_safely(
        self,
        booking_id: str,
        customer_id: str,
        driver_id: str,
        vehicle_id: str,
        days_input: str | int,
    ) -> RentalBooking | None:
        """Menjalankan transaksi pemesanan dengan perlindungan try-except-else-finally."""
        booking: RentalBooking | None = None
        try:
            days = int(days_input)
            booking = self.service.create_booking(
                booking_id=booking_id.strip().upper(),
                customer_id=customer_id.strip().upper(),
                driver_id=driver_id.strip().upper(),
                vehicle_id=vehicle_id.strip().upper(),
                days=days,
            )
        except SmartFleetError as err:
            print(f"[GAGAL - ATURAN BISNIS] {err}")
            self.service.record_audit_log("FAILED", "CREATE_BOOKING", str(err))
        except ValueError as err:
            message = f"Input numerik tidak valid: {err}"
            print(f"[GAGAL - INPUT] {message}")
            self.service.record_audit_log("FAILED", "CREATE_BOOKING", message)
        except OSError as err:
            message = f"Gagal menyimpan data transaksi ke berkas JSON: {err}"
            print(f"[GAGAL - SISTEM BERKAS] {message}")
            self.service.record_audit_log("FAILED", "CREATE_BOOKING", message)
        else:
            print(f"[BERHASIL] Transaksi sewa tercatat: {booking}")
            self.service.record_audit_log(
                "SUCCESS",
                "CREATE_BOOKING",
                f"Booking {booking.booking_id} berhasil dibuat.",
            )
        finally:
            self.service.record_audit_log(
                "CLOSED",
                "CREATE_BOOKING",
                f"Sesi transaksi booking '{booking_id}' ditutup.",
            )
            print("--- Sesi transaksi pemesanan selesai diproses ---")

        return booking

    def execute_return_safely(
        self,
        booking_id: str,
        distance_input: str | float,
    ) -> RentalBooking | None:
        """Menjalankan transaksi pengembalian kendaraan dengan try-except-else-finally."""
        booking: RentalBooking | None = None
        try:
            trip_distance = float(distance_input)
            booking = self.service.complete_booking(
                booking_id=booking_id.strip().upper(),
                trip_distance_km=trip_distance,
            )
        except SmartFleetError as err:
            print(f"[GAGAL - ATURAN BISNIS] {err}")
            self.service.record_audit_log("FAILED", "COMPLETE_BOOKING", str(err))
        except ValueError as err:
            message = f"Input jarak tempuh tidak valid: {err}"
            print(f"[GAGAL - INPUT] {message}")
            self.service.record_audit_log("FAILED", "COMPLETE_BOOKING", message)
        except OSError as err:
            message = f"Gagal memperbarui data ke berkas JSON: {err}"
            print(f"[GAGAL - SISTEM BERKAS] {message}")
            self.service.record_audit_log("FAILED", "COMPLETE_BOOKING", message)
        else:
            print(f"[BERHASIL] Pengembalian armada selesai: {booking}")
            print(f"           Odometer terbaru: {booking.vehicle.mileage:,.1f} km")
            self.service.record_audit_log(
                "SUCCESS",
                "COMPLETE_BOOKING",
                f"Booking {booking.booking_id} selesai (+{trip_distance:.1f} km).",
            )
        finally:
            self.service.record_audit_log(
                "CLOSED",
                "COMPLETE_BOOKING",
                f"Sesi pengembalian '{booking_id}' ditutup.",
            )
            print("--- Sesi pengembalian kendaraan selesai diproses ---")

        return booking

    def _interactive_register_vehicle(self) -> None:
        """Menangani pendaftaran kendaraan baru dari input CLI."""
        try:
            print("\n[1] Kendaraan BBM (FuelVehicle)  [2] Kendaraan Listrik (ElectricVehicle)")
            v_type = input("Pilih jenis kendaraan (1/2): ").strip()
            v_id = input("ID Kendaraan (contoh: V03): ").strip().upper()
            brand = input("Merek: ").strip()
            model = input("Model: ").strip()
            plate = input("Plat Nomor (contoh: DB 1234 AA): ").strip()
            rate = float(input("Tarif Harian (Rp): ").strip())

            if v_type == "1":
                fuel_type = input("Jenis BBM (Pertalite/Pertamax/Solar): ").strip()
                cc = int(input("Kapasitas Mesin (cc): ").strip())
                kml = float(input("Efisiensi (km/liter): ").strip())
                vehicle = FuelVehicle(v_id, brand, model, plate, rate, fuel_type, cc, kml)
            elif v_type == "2":
                kwh = float(input("Kapasitas Baterai (kWh): ").strip())
                range_km = int(input("Jarak Tempuh Maksimal (km): ").strip())
                charge_hrs = float(input("Waktu Pengisian (jam): ").strip())
                vehicle = ElectricVehicle(
                    v_id, brand, model, plate, rate, kwh, range_km, charge_hrs
                )
            else:
                raise SmartFleetError("Pilihan jenis kendaraan hanya 1 atau 2.")

            self.service.register_vehicle(vehicle)
        except SmartFleetError as err:
            print(f"[GAGAL - ATURAN BISNIS] {err}")
        except ValueError as err:
            print(f"[GAGAL - INPUT] Format angka tidak valid: {err}")
        except OSError as err:
            print(f"[GAGAL - SISTEM BERKAS] Gagal menyimpan data: {err}")
        else:
            print(f"[BERHASIL] Armada terdaftar: {vehicle}")
        finally:
            print("--- Sesi pendaftaran armada selesai ---")

    def _interactive_register_customer_and_driver(self) -> None:
        """Menangani pendaftaran pelanggan, sopir, atau top-up deposit."""
        try:
            print("\n[1] Daftar Pelanggan  [2] Daftar Sopir  [3] Top-Up Deposit")
            sub = input("Pilih aksi (1/2/3): ").strip()
            if sub == "1":
                c_id = input("ID Pelanggan (contoh: C02): ").strip().upper()
                name = input("Nama Pelanggan: ").strip()
                phone = input("Nomor Telepon: ").strip()
                deposit = float(input("Deposit Awal (Rp): ").strip())
                customer = self.service.register_customer(
                    Customer(c_id, name, phone, deposit)
                )
                msg = f"Pelanggan terdaftar: {customer}"
            elif sub == "2":
                d_id = input("ID Sopir (contoh: D02): ").strip().upper()
                name = input("Nama Sopir: ").strip()
                sim = input("Nomor SIM: ").strip().upper()
                driver = self.service.register_driver(Driver(d_id, name, sim))
                msg = f"Sopir terdaftar: {driver}"
            elif sub == "3":
                c_id = input("ID Pelanggan: ").strip().upper()
                amount = float(input("Nominal Top-Up (Rp): ").strip())
                customer = self.service.top_up_customer_deposit(c_id, amount)
                msg = f"Saldo baru {customer.name}: Rp{customer.deposit_balance:,.0f}"
            else:
                raise SmartFleetError("Pilihan sub-menu tidak valid (pilih 1, 2, atau 3).")
        except SmartFleetError as err:
            print(f"[GAGAL - ATURAN BISNIS] {err}")
        except ValueError as err:
            print(f"[GAGAL - INPUT] Nominal/input tidak valid: {err}")
        except OSError as err:
            print(f"[GAGAL - SISTEM BERKAS] Gagal menyimpan data: {err}")
        else:
            print(f"[BERHASIL] {msg}")
        finally:
            print("--- Sesi pengelolaan pengguna/sopir selesai ---")

    def run(self) -> None:
        """Menjalankan loop menu interaktif aplikasi SmartFleet."""
        while True:
            print("\n==========================================")
            print("   SMARTFLEET - FLEET RENTAL MANAGEMENT   ")
            print("==========================================")
            print("1. Lihat Daftar Armada & Status")
            print("2. Daftarkan Armada Baru")
            print("3. Kelola Pelanggan, Sopir, & Deposit")
            print("4. Buat Transaksi Sewa (Booking)")
            print("5. Selesaikan Sewa (Pengembalian Armada)")
            print("6. Lihat Transaksi Aktif & Audit Log")
            print("0. Keluar")

            choice = input("Pilih menu (0-6): ").strip()
            if choice == "1":
                print("\n--- Daftar Seluruh Armada ---")
                if not self.service.vehicles:
                    print("Belum ada armada terdaftar.")
                for v in self.service.vehicles:
                    print(f"  {v} | Efisiensi: {v.get_energy_efficiency()}")
            elif choice == "2":
                self._interactive_register_vehicle()
            elif choice == "3":
                self._interactive_register_customer_and_driver()
            elif choice == "4":
                b_id = input("ID Booking (contoh: B02): ")
                c_id = input("ID Pelanggan: ")
                d_id = input("ID Sopir: ")
                v_id = input("ID Kendaraan: ")
                days = input("Durasi Sewa (hari): ")
                self.execute_booking_safely(b_id, c_id, d_id, v_id, days)
            elif choice == "5":
                b_id = input("ID Booking yang dikembalikan: ")
                dist = input("Jarak Tempuh Perjalanan (km): ")
                self.execute_return_safely(b_id, dist)
            elif choice == "6":
                print("\n--- Transaksi Aktif ---")
                for b in self.service.list_active_bookings():
                    print(f"  {b}")
                print("\n--- Jejak Audit Transaksi ---")
                for log in self.service.transaction_logs[-5:]:
                    print(f"  {log}")
            elif choice == "0":
                print("Menyimpan status akhir dan keluar dari SmartFleet. Sampai jumpa!")
                break
            else:
                print("[PERINGATAN] Menu tidak tersedia, pilih angka 0 hingga 6.")


if __name__ == "__main__":
    app = SmartFleetApp()
    app.run()