"""
SISTEM ANTREAN KLINIK "HOSPITAL FAMILY"
Final Project Algorithm and Programming - Kelompok 6

Ide Utama:
* Nomor REGISTRASI menentukan urutan pemeriksaan.
* DAFTAR ULANG (daful) hanya KONFIRMASI KEHADIRAN, tidak menerbitkan nomor baru.
* Saat giliran pasien tiba tetapi ia belum hadir, pasien digeser 2 posisi ke bawah
(contoh: 1, 2, 3, 4, 5 dan pasien 2 belum hadir -> 1, 3, 4, 2, 5)
* Antrean dipisah per TANGGAL dan SESI. Pasien beda tanggal / beda sesi
tidak saling menunggu.
"""

import datetime


class Pasien:
    def __init__(self, no_registrasi, nama, nik, telepon, tanggal, sesi, durasi, kunci):
        self.no_registrasi = no_registrasi
        self.nama = nama
        self.nik = nik
        self.telepon = telepon
        self.tanggal = tanggal
        self.sesi = sesi
        self.durasi = durasi
        self.kunci = kunci              # penanda antrean, contoh "2026-12-21|1"
        self.status_hadir = False
        self.status_pemeriksaan = "Menunggu"


class Klinik:
    def __init__(self):
        self.daftar_pasien = {}         # no_registrasi -> Pasien
        self.daftar_antrean = {}        # kunci (tanggal|sesi) -> list no_registrasi
        self.nomor_berikutnya = 1
        self.pasien_sudah_digeser = set()
        self.rata_durasi = 15
        self.kuota_per_sesi = 16        # 4 jam x 60 menit / 15 menit per pasien
        self.daftar_sesi = {
            "1": "Pagi (08.00-11.59)",
            "2": "Siang (12.00-15.59)",
            "3": "Sore (16.00-19.59)",
        }
        # 2 digit pertama NIK = kode provinsi
        self.kode_provinsi = [11, 12, 13, 14, 15, 16, 17, 18, 19, 21,
                            31, 32, 33, 34, 35, 36, 51, 52, 53,
                            61, 62, 63, 64, 65, 71, 72, 73, 74, 75, 76,
                            81, 82, 91, 92, 93, 94, 95, 96]

    # ---------- BANTUAN ----------
    def buat_kunci(self, tanggal, kode_sesi):
        """supaya urutan tanggal benar saat diurutkan."""
        bagian = tanggal.split("-")
        return bagian[2] + "-" + bagian[1] + "-" + bagian[0] + "|" + kode_sesi

    def jumlah_terdaftar(self, kunci):
        jumlah = 0
        for pasien in self.daftar_pasien.values():
            if pasien.kunci == kunci:
                jumlah += 1
        return jumlah

    def sudah_terdaftar(self, nik, kunci):
        for pasien in self.daftar_pasien.values():
            if pasien.nik == nik and pasien.kunci == kunci:
                return True
        return False

    def nama_pemilik_nik(self, nik):
        """Mengembalikan nama pemilik NIK jika NIK sudah pernah terdaftar, kalau belum -> ''."""
        for pasien in self.daftar_pasien.values():
            if pasien.nik == nik:
                return pasien.nama
        return ""

    # ---------- VALIDASI ----------
    def input_nama(self):
        while True:
            nama = input("Nama pasien       : ")
            if not nama.replace(" ", "").isalpha():
                print("Nama hanya boleh huruf dan spasi!")
            elif not nama.istitle():
                print("Nama harus diawali huruf besar!")
            else:
                return nama

    def input_nik(self, nama):
        while True:
            nik = input("NIK               : ")
            if not nik.isdigit():
                print("NIK harus berupa angka!")
                continue
            if len(nik) != 16:
                print("NIK harus terdiri dari 16 digit!")
                continue
            if int(nik[0:2]) not in self.kode_provinsi:
                print("2 digit pertama NIK (kode provinsi) tidak dikenal!")
                continue

            # digit ke-7 sampai 12 = tanggal lahir (DDMMYY), perempuan: tanggal + 40
            hari = int(nik[6:8])
            bulan = int(nik[8:10])
            if hari > 40:
                hari = hari - 40
            try:
                datetime.date(2000, bulan, hari)    # tahun 2000 dipakai agar 29 Feb lolos
            except ValueError:
                print("Digit ke-7 sampai 12 NIK (tanggal lahir) tidak valid!")
                continue

            if int(nik[12:16]) == 0:
                print("4 digit terakhir NIK tidak boleh 0000!")
                continue

            pemilik = self.nama_pemilik_nik(nik)
            if pemilik != "" and pemilik != nama:
                print("NIK ini sudah terdaftar atas nama", pemilik + "!")
                continue

            return nik

    def input_telepon(self):
        while True:
            telepon = input("Nomor telepon     : +62")
            if not telepon.isdigit():
                print("Nomor telepon harus berupa angka!")
            elif not telepon.startswith("8"):
                print("Nomor telepon harus diawali angka 8 (tanpa 0), contoh: 81234567890")
            elif len(telepon) < 9 or len(telepon) > 12:
                print("Nomor telepon harus 9-12 digit (setelah +62)!")
            else:
                return "+62" + telepon

    def input_tanggal(self):
        while True:
            teks = input("Tanggal periksa   (DD-MM-YYYY): ")
            try:
                tanggal = datetime.datetime.strptime(teks.strip(), "%d-%m-%Y").date()
            except ValueError:
                print("Format tanggal salah! Gunakan DD-MM-YYYY, contoh 02-10-2026")
                continue

            if tanggal < datetime.date.today():
                print("Tanggal periksa tidak boleh sebelum hari ini!")
            else:
                return tanggal.strftime("%d-%m-%Y")

    def input_sesi(self):
        """Mengembalikan kode sesi ('1', '2', atau '3')."""
        print("Pilih sesi pemeriksaan:")
        for kode in self.daftar_sesi:
            print(f"  {kode}. {self.daftar_sesi[kode]}")

        while True:
            pilihan = input("Sesi (1-3)        : ").strip()
            if pilihan in self.daftar_sesi:
                return pilihan
            print("Pilihan sesi tidak valid! Pilih 1, 2, atau 3.")

    # 1. Pendaftaran awal pasien
    def registrasi(self):
        print("\n=== PENDAFTARAN PASIEN ===")

        nama = self.input_nama()
        nik = self.input_nik(nama)
        telepon = self.input_telepon()

        # tanggal & sesi diulang sampai jadwalnya tersedia
        while True:
            tanggal = self.input_tanggal()
            kode_sesi = self.input_sesi()
            kunci = self.buat_kunci(tanggal, kode_sesi)

            if self.jumlah_terdaftar(kunci) >= self.kuota_per_sesi:
                print(f"\nSesi ini sudah penuh (maksimal {self.kuota_per_sesi} pasien).")
                print("Silakan pilih tanggal atau sesi lain.\n")
            elif self.sudah_terdaftar(nik, kunci):
                print("\nNIK ini sudah terdaftar pada tanggal dan sesi yang sama!")
                print("Silakan pilih tanggal atau sesi lain.\n")
            else:
                break

        sesi = self.daftar_sesi[kode_sesi]
        no_reg = self.nomor_berikutnya
        pasien = Pasien(no_reg, nama, nik, telepon, tanggal, sesi, self.rata_durasi, kunci)

        self.daftar_pasien[no_reg] = pasien
        if kunci not in self.daftar_antrean:
            self.daftar_antrean[kunci] = []
        self.daftar_antrean[kunci].append(no_reg)

        posisi = self.daftar_antrean[kunci].index(no_reg) + 1
        estimasi = (posisi - 1) * self.rata_durasi

        self.nomor_berikutnya += 1

        print("\nRegistrasi berhasil!")
        print("Nomor registrasi :", no_reg)
        print("Jadwal periksa   :", tanggal, "-", sesi)
        print("Posisi antrean   :", posisi)
        print("Estimasi menunggu:", estimasi, "menit")
        print("Simpan nomor ini untuk daftar ulang.")

    # 2. Konfirmasi kehadiran
    def daftar_ulang(self):
        print("\n=== KONFIRMASI KEHADIRAN ===")

        try:
            no_reg = int(input("Masukkan nomor registrasi: "))

            if no_reg not in self.daftar_pasien:
                print("Nomor registrasi tidak ditemukan!")
                return

            pasien = self.daftar_pasien[no_reg]

            if pasien.status_hadir:
                print("Pasien sudah melakukan daftar ulang.")
            elif pasien.status_pemeriksaan == "Selesai":
                print("Pemeriksaan pasien sudah selesai.")
            else:
                pasien.status_hadir = True
                print("\nKonfirmasi kehadiran berhasil!")
                print("Nama pasien:", pasien.nama)
                print("Jadwal     :", pasien.tanggal, "-", pasien.sesi)
                print("Nomor antrean tetap:", no_reg)

        except ValueError:
            print("Masukkan nomor registrasi berupa angka!")

    # 3. Memperbarui urutan satu antrean (satu tanggal + satu sesi)
    def perbarui_antrean(self, kunci):
        antrean = self.daftar_antrean[kunci]
        urutan_awal = antrean.copy()

        for no_reg in urutan_awal:
            pasien = self.daftar_pasien[no_reg]

            if (not pasien.status_hadir
                    and no_reg not in self.pasien_sudah_digeser
                    and pasien.status_pemeriksaan == "Menunggu"):

                posisi = antrean.index(no_reg)
                antrean.pop(posisi)
                posisi_baru = min(posisi + 2, len(antrean))
                antrean.insert(posisi_baru, no_reg)
                self.pasien_sudah_digeser.add(no_reg)

    # 4. Menampilkan daftar antrean (semua tanggal & sesi, masing-masing terpisah)
    def tampilkan_antrean(self):
        print("\n=== DAFTAR ANTREAN KLINIK ===")

        ada_antrean = False

        for kunci in sorted(self.daftar_antrean):       # urut tanggal, lalu sesi
            antrean = self.daftar_antrean[kunci]
            if len(antrean) == 0:
                continue

            ada_antrean = True
            self.perbarui_antrean(kunci)

            pasien_pertama = self.daftar_pasien[antrean[0]]
            print("\n--------------------------------------------")
            print("Tanggal:", pasien_pertama.tanggal, "| Sesi:", pasien_pertama.sesi)
            print("--------------------------------------------")

            for posisi, no_reg in enumerate(antrean, start=1):
                pasien = self.daftar_pasien[no_reg]
                status = "Hadir" if pasien.status_hadir else "Belum Hadir"          
                estimasi = (posisi - 1) * self.rata_durasi

                print(
                    f"Posisi {posisi} | "
                    f"Registrasi {no_reg} | "
                    f"{pasien.nama} | "
                    f"{status} | "
                    f"Estimasi: {estimasi} menit"
                )

        if not ada_antrean:
            print("Belum ada pasien dalam antrean.")

    # bantuan untuk pemanggilan: memilih antrean mana yang dipanggil
    def pilih_antrean(self):
        daftar_kunci = []
        for kunci in sorted(self.daftar_antrean):
            if len(self.daftar_antrean[kunci]) > 0:
                daftar_kunci.append(kunci)

        if len(daftar_kunci) == 0:
            return None

        print("Pilih antrean yang akan dipanggil:")
        for i in range(len(daftar_kunci)):
            antrean = self.daftar_antrean[daftar_kunci[i]]
            pasien = self.daftar_pasien[antrean[0]]
            print(f"  {i + 1}. {pasien.tanggal} - {pasien.sesi} ({len(antrean)} pasien)")

        while True:
            pilihan = input("Nomor antrean     : ")
            if pilihan.isdigit() and 1 <= int(pilihan) <= len(daftar_kunci):
                return daftar_kunci[int(pilihan) - 1]
            print(f"Pilih angka 1 sampai {len(daftar_kunci)}!")

    # 5. Memanggil pasien
    def panggil_pasien(self):
        print("\n=== PEMANGGILAN PASIEN ===")

        kunci = self.pilih_antrean()

        if kunci is None:
            print("Tidak ada pasien yang menunggu.")
            return

        self.perbarui_antrean(kunci)
        antrean = self.daftar_antrean[kunci]

        pasien_ditemukan = False

        for no_reg in antrean.copy():
            pasien = self.daftar_pasien[no_reg]

            if pasien.status_hadir:
                pasien.status_pemeriksaan = "Dipanggil"
                antrean.remove(no_reg)

                print("\nPasien dipanggil!")
                print("Nama:", pasien.nama)
                print("Nomor registrasi:", no_reg)
                print("Jadwal:", pasien.tanggal, "-", pasien.sesi)

                pasien_ditemukan = True
                break

        if not pasien_ditemukan:
            print("Belum ada pasien yang hadir.")
            print("Pemeriksaan menunggu konfirmasi kehadiran.")

    # 6. Menyelesaikan pemeriksaan
    def selesai_periksa(self):
        print("\n=== SELESAI PEMERIKSAAN ===")

        try:
            no_reg = int(input("Nomor registrasi pasien: "))

            if no_reg not in self.daftar_pasien:
                print("Nomor registrasi tidak ditemukan.")
                return

            pasien = self.daftar_pasien[no_reg]

            if pasien.status_pemeriksaan != "Dipanggil":
                print("Pasien belum dipanggil.")
                return

            pasien.status_pemeriksaan = "Selesai"
            print("Pemeriksaan", pasien.nama, "selesai.")

        except ValueError:
            print("Nomor harus berupa angka!")

    # 7. Melihat informasi pasien
    def cari_pasien(self):
        print("\n=== CARI DATA PASIEN ===")

        try:
            no_reg = int(input("Nomor registrasi: "))

            if no_reg not in self.daftar_pasien:
                print("Data pasien tidak ditemukan.")
                return

            pasien = self.daftar_pasien[no_reg]
            kehadiran = "Sudah hadir" if pasien.status_hadir else "Belum hadir"

            print("\nNama:", pasien.nama)
            print("NIK:", pasien.nik)
            print("Telepon:", pasien.telepon)
            print("Tanggal:", pasien.tanggal)
            print("Sesi:", pasien.sesi)
            print("Nomor registrasi:", pasien.no_registrasi)
            print("Kehadiran:", kehadiran)
            print("Status:", pasien.status_pemeriksaan)

        except ValueError:
            print("Masukkan nomor yang benar!")


# PROGRAM UTAMA
klinik = Klinik()

while True:
    print("\n================================")
    print("         SISTEM ANTREAN")
    print("        HOSPITAL FAMILY")
    print("================================")
    print("1. Pendaftaran Awal")
    print("2. Daftar Ulang (Konfirmasi)")
    print("3. Lihat Daftar Antrean")
    print("4. Panggil Pasien")
    print("5. Selesaikan Pemeriksaan")
    print("6. Cari Data Pasien")
    print("7. Keluar")

    pilihan_menu = input("\nPilih menu (1-7): ")

    if pilihan_menu == "1":
        klinik.registrasi()
    elif pilihan_menu == "2":
        klinik.daftar_ulang()
    elif pilihan_menu == "3":
        klinik.tampilkan_antrean()
    elif pilihan_menu == "4":
        klinik.panggil_pasien()
    elif pilihan_menu == "5":
        klinik.selesai_periksa()
    elif pilihan_menu == "6":
        klinik.cari_pasien()
    elif pilihan_menu == "7":
        print("Terima kasih telah menggunakan sistem antrean!")
        break
    else:
        print("Pilihan tidak valid. Silakan coba lagi.")

    input("\nTekan Enter untuk lanjut...")
