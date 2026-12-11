"""
SISTEM ANTREAN KLINIK "HOSPITAL FAMILY"
Final Project Algorithm and Programming - Kelompok 6

Ide Utama:
* Nomor REGISTRASI menentukan urutan pemeriksaan.
* DAFTAR ULANG (daful) hanya KONFIRMASI KEHADIRAN, tidak menerbitkan nomor baru.
* Saat giliran pasien tiba tetapi ia belum hadir, pasien digeser 2 posisi ke bawah
  (contoh: 1, 2, 3, 4, 5 dan pasien 2 belum hadir -> 1, 3, 4, 2, 5)
* Pasien yang sudah digeser maks_geser kali dan tetap belum hadir dibatalkan.
"""
import datetime

class Pasien:
    def __init__(self, no_registrasi, nama, nik, telepon, tanggal, sesi, durasi):
        self.no_registrasi = no_registrasi
        self.nama = nama
        self.nik = nik
        self.telepon = telepon
        self.tanggal = tanggal
        self.sesi = sesi
        self.durasi = durasi
        self.status_hadir = False
        self.status_pemeriksaan = "Menunggu"


class Klinik:
    def __init__(self):
        self.daftar_pasien = {}
        self.daftar_antrean = []
        self.nomor_berikutnya = 1
        self.pasien_sudah_digeser = set()
        self.rata_durasi = 15
        self.daftar_sesi = {
            "1": "Pagi (08.00-11.59)",
            "2": "Siang (12.00-15.59)",
            "3": "Sore (16.00-19.59)",
        }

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

    def input_nik(self):
        while True:
            nik = input("NIK               : ")
            if not nik.isdigit():
                print("NIK harus berupa angka!")
            elif len(nik) != 16:
                print("NIK harus terdiri dari 16 digit!")
            else:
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
                print("Format tanggal salah! Gunakan DD-MM-YYYY, contoh 21-12-2026")
                continue

            if tanggal < datetime.date.today():
                print("Tanggal periksa tidak boleh sebelum hari ini!")
            else:
                return tanggal.strftime("%d-%m-%Y")

    def input_sesi(self):
        print("Pilih sesi pemeriksaan:")
        for kode in self.daftar_sesi:
            print(f"  {kode}. {self.daftar_sesi[kode]}")

        while True:
            pilihan = input("Sesi (1-3)        : ").strip()
            if pilihan in self.daftar_sesi:
                return self.daftar_sesi[pilihan]
            print("Pilihan sesi tidak valid! Pilih 1, 2, atau 3.")

    def input_tidak_kosong(self, prompt):
        while True:
            teks = input(prompt)
            if teks.strip() == "":
                print("Tidak boleh kosong!")
            else:
                return teks

    # 1. Pendaftaran awal pasien
    def registrasi(self):
        print("\n=== PENDAFTARAN PASIEN ===")

        nama = self.input_nama()
        nik = self.input_nik()
        telepon = self.input_telepon()
        tanggal = self.input_tanggal()
        sesi = self.input_sesi()
      
        no_reg = self.nomor_berikutnya
        pasien = Pasien(no_reg, nama, nik, telepon, tanggal, sesi, self.rata_durasi)

        self.daftar_pasien[no_reg] = pasien
        self.daftar_antrean.append(no_reg)
        self.nomor_berikutnya += 1

        print("\nRegistrasi berhasil!")
        print("Nomor registrasi:", no_reg)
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
                print("Nomor antrean tetap:", no_reg)

        except ValueError:
            print("Masukkan nomor registrasi berupa angka!")

    # 3. Memperbarui urutan antrean
    def perbarui_antrean(self):
        urutan_awal = self.daftar_antrean.copy()

        for no_reg in urutan_awal:
            pasien = self.daftar_pasien[no_reg]

            if (not pasien.status_hadir
                    and no_reg not in self.pasien_sudah_digeser
                    and pasien.status_pemeriksaan == "Menunggu"):

                posisi = self.daftar_antrean.index(no_reg)
                self.daftar_antrean.pop(posisi)
                posisi_baru = min(posisi + 2, len(self.daftar_antrean))
                self.daftar_antrean.insert(posisi_baru, no_reg)
                self.pasien_sudah_digeser.add(no_reg)

    # 4. Menampilkan daftar antrean
    def tampilkan_antrean(self):
        print("\n=== DAFTAR ANTREAN KLINIK ===")

        if not self.daftar_antrean:
            print("Belum ada pasien dalam antrean.")
            return

        self.perbarui_antrean()

        for posisi, no_reg in enumerate(self.daftar_antrean, start=1):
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

    # 5. Memanggil pasien
    def panggil_pasien(self):
        print("\n=== PEMANGGILAN PASIEN ===")

        self.perbarui_antrean()

        if not self.daftar_antrean:
            print("Tidak ada pasien yang menunggu.")
            return

        pasien_ditemukan = False

        for no_reg in self.daftar_antrean.copy():
            pasien = self.daftar_pasien[no_reg]

            if pasien.status_hadir:
                pasien.status_pemeriksaan = "Dipanggil"
                self.daftar_antrean.remove(no_reg)

                print("\nPasien dipanggil!")
                print("Nama:", pasien.nama)
                print("Nomor registrasi:", no_reg)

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

            print("\nNama:", pasien.nama)
            print("NIK:", pasien.nik)
            print("Telepon:", pasien.telepon)
            print("Tanggal:", pasien.tanggal)
            print("Sesi:", pasien.sesi)
            print("Nomor registrasi:", pasien.no_registrasi)
            print("Kehadiran:", pasien.status_hadir)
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
