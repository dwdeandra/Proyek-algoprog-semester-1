"""
SISTEM ANTREAN KLINIK "HOSPITAL FAMILY"
Final Project Algorithm and Programming - Kelompok 6

Ide Utama:
* Nomor REGISTRASI menetukan urutan pemeriksaan. 
* DAFTAR ULANG (daful) hanya KONFIRMASI KEHADIRAN, tidak menerbitkan nomor baru.
* Saat giliran pasien tiba tetapi ia belum hadir, pasien digeser 2 posisi ke bawah (contoh: 1, 2, 3, 4, 5 dan 
pasien 2 belum hadir -> 1, 3, 4, 2, 5)
* Pasien yang sudah digeser maks_geser kali dan tetap belum hadir dibatalkan.
"""

from datetime import datetime

Nama_Pasien = ""
NIK = ""
Nomor_Telepon = ""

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

    # 1. Pendaftaran awal pasien
    def registrasi(self):
        print("\n=== PENDAFTARAN PASIEN ===")

        nama = input("Nama pasien       : ")
        nik = input("NIK               : ")
        telepon = input("Nomor telepon     : ")
        tanggal = input("Tanggal periksa   : ")
        sesi = input("Sesi pemeriksaan  : ")

        no_reg = self.nomor_berikutnya
        pasien = Pasien(
            no_reg, nama, nik, telepon,
            tanggal, sesi, self.rata_durasi
        )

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

                posisi_baru = min(
                    posisi + 2,
                    len(self.daftar_antrean)
                )

                self.daftar_antrean.insert(posisi_baru, no_reg)

                self.pasien_sudah_digeser.add(no_reg)

    # 4. Menampilkan daftar antrean
    def tampilkan_antrean(self):
        print("\n=== DAFTAR ANTREAN KLINIK ===")

        if not self.daftar_antrean:
            print("Belum ada pasien dalam antrean.")
            return

        self.perbarui_antrean()

        for posisi, no_reg in enumerate(
            self.daftar_antrean, start=1
        ):
            pasien = self.daftar_pasien[no_reg]

            status = (
                "Hadir" if pasien.status_hadir
                else "Belum Hadir"
            )

            estimasi = (
                (posisi - 1) * self.rata_durasi
            )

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
    print("   KLINIK RUMAH SEHAT KELUARGA")
    print("       SISTEM ANTREAN")
    print("================================")
  
    print("1. Pendaftaran Awal")
    print("2. Daftar Ulang (Konfirmasi)")
    print("3. Lihat Daftar Antrean")
    print("4. Panggil Pasien")
    print("5. Selesaikan Pemeriksaan")
    print("6. Cari Data Pasien")
    print("7. Keluar")

    pilihan_menu = input("\nPilih menu (1-7): ")
    if not (pilihan_menu,isnumeric()):
      print ("Masukkan angka: )
      continue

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

# VALIDASI
def validasi_data_pasien (nama, NIK, telepon):
    nama = nama.strip()

#insert data
match pilihan_menu:
  case "1":
    while True:
      nama_input = input ("Masukkan nama lengkap anda: ")
        continue
      if not name_input.replace (" ", "").isalpha():
         continue
      if not name_input.strip().istitle():
         continue
      Nama_Pasien = name_input
      break
      
    while True:
      NIK_input = input ("Masukkan NIK anda sesuai KTP: )
        continue
      if not NIK_input.isnumeric().int(NIK_input):
        continue
      if not (NIK_input > 15:)
        continue
      NIK = NIK_input
      break
      
    while True:
      telepon_input = input ("Masukkan nomor telepon aktif: )
        continue
        if not len (telepon_input) >= 11 and len (telepon_input) <= 13
      Nomor_Telepon = telepon_input
      break

  case "2":
                   
