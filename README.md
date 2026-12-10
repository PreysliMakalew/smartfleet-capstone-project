# SmartFleet — Sistem Manajemen Penyewaan Armada

**SmartFleet** adalah aplikasi manajemen penyewaan armada kendaraan (BBM dan Listrik) berbasis Python 3.12+ yang dirancang menggunakan arsitektur berorientasi objek (*Object-Oriented Programming*), persistensi data JSON, validasi batas data ketat, serta penanganan eksepsi transaksional terpadu.

---

## Fitur Utama & Pilar Arsitektur

| Konsep / Lapisan | Implementasi di SmartFleet |
| :--- | :--- |
| **Abstraction & Inheritance** | Kelas induk abstrak `Vehicle` (`models/base.py`) diturunkan ke `FuelVehicle` dan `ElectricVehicle` (`models/domain.py`). |
| **Polymorphism** | Metode `calculate_rental_fee()` dan `get_energy_efficiency()` menghitung tarif serta efisiensi secara spesifik (biaya emisi pada BBM, diskon ramah lingkungan 10% pada EV). |
| **Encapsulation** | Atribut sensitif seperti `__mileage` dan `__deposit_balance` dilindungi melalui `@property` *getter* dan *setter* tervalidasi untuk mencegah nilai negatif atau mundur. |
| **Composition & Aggregation** | Relasi *Composition* (`FuelVehicle` $\rightarrow$ `EngineSpec`, `ElectricVehicle` $\rightarrow$ `BatteryPack`) dan *Aggregation* (`RentalBooking` menghubungkan `Customer`, `Driver`, dan `Vehicle`). |
| **Custom Exception Hierarchy** | Seluruh kesalahan domain mewarisi `SmartFleetError` (`exceptions/custom_exceptions.py`) dengan pesan kesalahan spesifik dan informatif. |
| **Transactional Safety** | `SmartFleetApp` (`main.py`) membalut alur transaksi dengan blok `try-except-else-finally` disertai pencatatan *audit log* berstempel waktu. |
| **Data Persistence** | `StorageManager` (`storage/persistence.py`) menyerialisasi dan memulihkan seluruh objek beserta referensinya ke `data/app_data.json` menggunakan `pathlib.Path`. |

---

## Struktur Direktori Proyek

```text
smartfleet_capstone_project/
├── data/
│   └── app_data.json              # Penyimpanan status entitas & transaksi (JSON)
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py       # Hirarki SmartFleetError & eksepsi spesifik domain
├── models/
│   ├── __init__.py
│   ├── base.py                    # Kelas abstrak Vehicle & validasi plat nomor
│   ├── domain.py                  # FuelVehicle, ElectricVehicle, Customer, Driver, RentalBooking
│   ├── services.py                # FleetRentalService (orkestrasi logika bisnis)
│   └── validators.py              # Fungsi validasi batas numerik, teks, telepon, & SIM
├── storage/
│   ├── __init__.py
│   └── persistence.py             # StorageManager (baca/tulis JSON)
├── tests/
│   ├── __init__.py
│   └── test_smartfleet.py         # 10 Unit & Integration Tests (unittest)
├── .gitignore
├── main.py                        # Titik masuk aplikasi CLI & SmartFleetApp
└── README.md                      # Dokumentasi proyek