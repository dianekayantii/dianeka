"""
========================================================================
 TUGAS: IMPLEMENTASI ALGORITMA GENETIKA (GENETIC ALGORITHM)
 UNTUK PENCARIAN KATA DALAM KAMUS BAHASA DAERAH (BAHASA MAKASSAR)
========================================================================
 Deskripsi:
   Program ini mengimplementasikan Algoritma Genetika untuk "menemukan"
   sebuah kata target yang terdapat pada kamus Bahasa Makassar.
   Algoritma genetika bekerja dengan cara mengevolusikan sekumpulan
   kromosom (individu) acak sehingga -- generasi demi generasi --
   semakin mendekati (atau berhasil menyamai) kata target.

   Representasi kromosom : untai karakter (string) dengan panjang sama
                            dengan panjang kata target.
   Fitness                : jumlah huruf yang sama & berada pada posisi
                            yang sama dengan kata target.
   Seleksi                : Roulette Wheel Selection (seleksi roda roulette)
   Crossover               : One-point crossover (crossover satu titik)
   Mutasi                  : Random reset mutation per-gen (huruf)

 Penulis : Mahasiswa
========================================================================
"""

import random
import string

# ------------------------------------------------------------------
# 1. DATABASE / DATASET KAMUS BAHASA DAERAH (BAHASA MAKASSAR)
# ------------------------------------------------------------------
# Struktur: { "kata_makassar": "arti_bahasa_indonesia" }
KAMUS = {
    "bosi":      "hujan",
    "matahari":  "matahari",     # dipertahankan sbg kata pembanding (indo)
    "karaeng":   "raja / bangsawan",
    "kanre":     "makan / nasi",
    "je'ne":     "air",
    "bunga":     "bunga",
    "bicara":    "bicara / perkara",
    "lompo":     "besar",
    "cakdi":     "kecil",
    "battu":     "datang",
    "lari":      "lari",
    "ballak":    "rumah",
}
# Catatan: dataset di atas dapat dikembangkan (>10 kata) sesuai
# ketentuan tugas. Semua kata bersifat lowercase agar representasi
# kromosom (huruf a-z) konsisten.

ALPHABET = string.ascii_lowercase + " '"  # huruf a-z + spasi + apostrof


# ------------------------------------------------------------------
# 2. KELAS ALGORITMA GENETIKA
# ------------------------------------------------------------------
class AlgoritmaGenetika:
    def __init__(self, target, ukuran_populasi=6, laju_mutasi=0.1,
                 laju_crossover=0.8, seed=None):
        self.target = target.lower()
        self.panjang = len(self.target)
        self.ukuran_populasi = ukuran_populasi
        self.laju_mutasi = laju_mutasi
        self.laju_crossover = laju_crossover
        if seed is not None:
            random.seed(seed)

        self.populasi = []
        self.nilai_fitness = []
        self.probabilitas = []
        self.kumulatif = []
        self.pasangan_induk = []
        self.hasil_crossover = []
        self.hasil_mutasi = []
        self.populasi_baru = []

    # ---------- INISIALISASI POPULASI ----------
    def buat_individu_acak(self):
        return "".join(random.choice(ALPHABET) for _ in range(self.panjang))

    def inisialisasi_populasi(self):
        self.populasi = [self.buat_individu_acak()
                          for _ in range(self.ukuran_populasi)]
        return self.populasi

    # ---------- FITNESS ----------
    def hitung_fitness(self, individu):
        """Fitness = jumlah huruf yang sama & posisinya sama dgn target."""
        return sum(1 for a, b in zip(individu, self.target) if a == b)

    def evaluasi_populasi(self):
        self.nilai_fitness = [self.hitung_fitness(ind) for ind in self.populasi]
        return self.nilai_fitness

    # ---------- SELEKSI ROULETTE WHEEL ----------
    def seleksi_roulette(self):
        # fitness dinaikkan +1 agar individu dgn fitness 0 tetap punya
        # peluang terpilih (mencegah pembagian dengan total = 0)
        fitness_adj = [f + 1 for f in self.nilai_fitness]
        total = sum(fitness_adj)
        self.probabilitas = [f / total for f in fitness_adj]

        kumulatif = []
        akum = 0
        for p in self.probabilitas:
            akum += p
            kumulatif.append(akum)
        self.kumulatif = kumulatif

        induk_terpilih = []
        angka_acak = []
        for _ in range(self.ukuran_populasi):
            r = random.random()
            angka_acak.append(r)
            for i, batas in enumerate(kumulatif):
                if r <= batas:
                    induk_terpilih.append(self.populasi[i])
                    break
        self.angka_acak_roulette = angka_acak
        self.induk_terpilih = induk_terpilih
        return induk_terpilih

    # ---------- CROSSOVER (SATU TITIK) ----------
    def crossover(self, induk1, induk2):
        if random.random() > self.laju_crossover or self.panjang < 2:
            return induk1, induk2, None
        titik = random.randint(1, self.panjang - 1)
        anak1 = induk1[:titik] + induk2[titik:]
        anak2 = induk2[:titik] + induk1[titik:]
        return anak1, anak2, titik

    def jalankan_crossover(self):
        induk = self.induk_terpilih
        self.pasangan_induk = []
        self.hasil_crossover = []
        for i in range(0, self.ukuran_populasi - 1, 2):
            induk1, induk2 = induk[i], induk[i + 1]
            anak1, anak2, titik = self.crossover(induk1, induk2)
            self.pasangan_induk.append((induk1, induk2, titik))
            self.hasil_crossover.extend([anak1, anak2])
        if len(self.hasil_crossover) < self.ukuran_populasi:
            self.hasil_crossover.append(induk[-1])
        return self.hasil_crossover

    # ---------- MUTASI ----------
    def mutasi(self, individu):
        individu = list(individu)
        posisi_mutasi = []
        for i in range(len(individu)):
            if random.random() < self.laju_mutasi:
                huruf_lama = individu[i]
                individu[i] = random.choice(ALPHABET)
                posisi_mutasi.append((i, huruf_lama, individu[i]))
        return "".join(individu), posisi_mutasi

    def jalankan_mutasi(self):
        self.hasil_mutasi = []
        self.detail_mutasi = []
        for ind in self.hasil_crossover:
            hasil, detail = self.mutasi(ind)
            self.hasil_mutasi.append(hasil)
            self.detail_mutasi.append(detail)
        return self.hasil_mutasi

    # ---------- GENERASI BARU ----------
    def bentuk_generasi_baru(self):
        self.populasi_baru = self.hasil_mutasi[:self.ukuran_populasi]
        return self.populasi_baru

    # ---------- SATU SIKLUS GENERASI PENUH ----------
    def satu_generasi(self, elitisme=False):
        if not self.populasi:
            self.inisialisasi_populasi()
        self.evaluasi_populasi()
        self.seleksi_roulette()
        self.jalankan_crossover()
        self.jalankan_mutasi()
        self.bentuk_generasi_baru()

        if elitisme:
            # Fitur pengembangan: individu terbaik generasi sebelumnya
            # dipertahankan agar solusi terbaik tidak pernah hilang.
            idx_terbaik_lama = self.nilai_fitness.index(max(self.nilai_fitness))
            individu_terbaik_lama = self.populasi[idx_terbaik_lama]
            fitness_baru_sementara = [self.hitung_fitness(ind) for ind in self.populasi_baru]
            idx_terburuk_baru = fitness_baru_sementara.index(min(fitness_baru_sementara))
            if self.hitung_fitness(individu_terbaik_lama) > fitness_baru_sementara[idx_terburuk_baru]:
                self.populasi_baru[idx_terburuk_baru] = individu_terbaik_lama

        fitness_baru = [self.hitung_fitness(ind) for ind in self.populasi_baru]
        return fitness_baru

    def jalankan_multi_generasi(self, maks_generasi=100, elitisme=True):
        """Fitur pengembangan (opsional): menjalankan GA berulang kali
        (multi generasi) sampai kata target ditemukan atau batas
        maksimum generasi tercapai. Mengembalikan riwayat fitness terbaik
        tiap generasi."""
        if not self.populasi:
            self.inisialisasi_populasi()
        riwayat_terbaik = []
        for gen in range(1, maks_generasi + 1):
            fitness_baru = self.satu_generasi(elitisme=elitisme)
            terbaik = max(fitness_baru)
            riwayat_terbaik.append(terbaik)
            self.populasi = self.populasi_baru
            if terbaik == self.panjang:
                idx = fitness_baru.index(terbaik)
                return gen, self.populasi_baru[idx], riwayat_terbaik
        idx = fitness_baru.index(max(fitness_baru))
        return maks_generasi, self.populasi_baru[idx], riwayat_terbaik


# ------------------------------------------------------------------
# 3. FUNGSI-FUNGSI TAMPILAN MENU
# ------------------------------------------------------------------
ga_terakhir = None  # menyimpan objek AlgoritmaGenetika hasil run terakhir


def tampilkan_kamus():
    print("\n=== DAFTAR KATA DALAM KAMUS BAHASA MAKASSAR ===")
    print(f"{'No':<4}{'Kata (Makassar)':<20}{'Arti (Indonesia)':<25}")
    print("-" * 49)
    for i, (kata, arti) in enumerate(KAMUS.items(), start=1):
        print(f"{i:<4}{kata:<20}{arti:<25}")
    print(f"\nTotal kata dalam kamus : {len(KAMUS)} kata")


def cari_kata():
    kata = input("Masukkan kata yang dicari (Bahasa Makassar): ").strip().lower()
    if kata in KAMUS:
        print(f"\nDitemukan! '{kata}' artinya: {KAMUS[kata]}")
    else:
        print(f"\nKata '{kata}' tidak ditemukan dalam kamus.")


def jalankan_algoritma_genetika():
    global ga_terakhir
    print("\nPilih kata target (dari kamus) untuk dicari menggunakan GA:")
    kata_list = list(KAMUS.keys())
    for i, k in enumerate(kata_list, start=1):
        print(f"  {i}. {k}")
    try:
        pilihan = int(input("Nomor kata target: "))
        target = kata_list[pilihan - 1]
    except (ValueError, IndexError):
        print("Pilihan tidak valid, menggunakan kata pertama sebagai target.")
        target = kata_list[0]

    ga = AlgoritmaGenetika(target, ukuran_populasi=6, laju_mutasi=0.1,
                            laju_crossover=0.8)
    ga.inisialisasi_populasi()
    fitness_baru = ga.satu_generasi()
    ga_terakhir = ga

    print(f"\nKata target : '{target}' (panjang {ga.panjang} karakter)")
    print("\n--- POPULASI AWAL & FITNESS (Generasi ke-0) ---")
    for i, (ind, f) in enumerate(zip(ga.populasi, ga.nilai_fitness), start=1):
        print(f"  Individu {i}: {ind:<15} fitness = {f}")

    print("\n--- HASIL SELEKSI ROULETTE WHEEL ---")
    for i, induk in enumerate(ga.induk_terpilih, start=1):
        print(f"  Induk terpilih {i}: {induk}")

    print("\n--- HASIL CROSSOVER (Generasi ke-1) ---")
    for i in range(0, len(ga.hasil_crossover), 2):
        print(f"  Anak {i+1}: {ga.hasil_crossover[i]}   Anak {i+2}: "
              f"{ga.hasil_crossover[i+1] if i+1 < len(ga.hasil_crossover) else '-'}")

    print("\n--- HASIL MUTASI ---")
    for i, ind in enumerate(ga.hasil_mutasi, start=1):
        print(f"  Individu {i}: {ind}")

    print("\n--- POPULASI BARU (GENERASI KE-1) & FITNESS ---")
    for i, (ind, f) in enumerate(zip(ga.populasi_baru, fitness_baru), start=1):
        tanda = "  <== COCOK!" if ind == target else ""
        print(f"  Individu {i}: {ind:<15} fitness = {f}{tanda}")

    terbaik = max(fitness_baru)
    print(f"\nFitness terbaik pada Generasi ke-1: {terbaik} dari {ga.panjang}")
    if terbaik == ga.panjang:
        print("Kata target BERHASIL ditemukan pada generasi ke-1!")
    else:
        print("Kata target belum sepenuhnya cocok, "
              "perlu generasi lanjutan (dapat dikembangkan mahasiswa).")


def jalankan_pengembangan_multi_generasi():
    """Menu tambahan (pengembangan): menjalankan GA hingga banyak generasi
    dengan elitisme, sampai kata target ditemukan persis."""
    print("\nPilih kata target (dari kamus) untuk mode multi-generasi:")
    kata_list = list(KAMUS.keys())
    for i, k in enumerate(kata_list, start=1):
        print(f"  {i}. {k}")
    try:
        pilihan = int(input("Nomor kata target: "))
        target = kata_list[pilihan - 1]
    except (ValueError, IndexError):
        target = kata_list[0]

    ga = AlgoritmaGenetika(target, ukuran_populasi=10, laju_mutasi=0.15,
                            laju_crossover=0.8)
    ga.inisialisasi_populasi()
    gen, individu_terbaik, riwayat = ga.jalankan_multi_generasi(
        maks_generasi=200, elitisme=True)
    print(f"\nTarget   : {target}")
    print(f"Ditemukan pada generasi ke- : {gen}")
    print(f"Individu terbaik            : {individu_terbaik}")
    print(f"Riwayat fitness terbaik (10 gen pertama): {riwayat[:10]}")


def tampilkan_populasi():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    print("\n=== POPULASI AWAL (GENERASI KE-0) ===")
    for i, ind in enumerate(ga_terakhir.populasi, start=1):
        print(f"  Individu {i}: {ind}")
    print("\n=== POPULASI BARU (GENERASI KE-1) ===")
    for i, ind in enumerate(ga_terakhir.populasi_baru, start=1):
        print(f"  Individu {i}: {ind}")


def hasil_fitness():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    ga = ga_terakhir
    print("\n=== HASIL PERHITUNGAN FITNESS (GENERASI KE-0) ===")
    for i, (ind, f) in enumerate(zip(ga.populasi, ga.nilai_fitness), start=1):
        print(f"  Individu {i}: {ind:<15} fitness = {f}  ->  "
              f"probabilitas = {ga.probabilitas[i-1]:.4f}")


def seleksi_roulette_menu():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    ga = ga_terakhir
    print("\n=== DETAIL SELEKSI ROULETTE WHEEL ===")
    print(f"{'Individu':<12}{'Fitness':<10}{'Prob.':<10}{'Kumulatif':<12}")
    for i in range(ga.ukuran_populasi):
        print(f"{ga.populasi[i]:<12}{ga.nilai_fitness[i]:<10}"
              f"{ga.probabilitas[i]:<10.4f}{ga.kumulatif[i]:<12.4f}")
    print("\nAngka acak & induk terpilih:")
    for i, (r, induk) in enumerate(zip(ga.angka_acak_roulette, ga.induk_terpilih), start=1):
        print(f"  r{i} = {r:.4f}  -> terpilih: {induk}")


def cross_over_menu():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    ga = ga_terakhir
    print("\n=== DETAIL CROSSOVER (SATU TITIK) ===")
    for i, (induk1, induk2, titik) in enumerate(ga.pasangan_induk, start=1):
        if titik is not None:
            print(f"  Pasangan {i}: {induk1} X {induk2}  | titik potong = {titik}")
        else:
            print(f"  Pasangan {i}: {induk1} X {induk2}  | tidak crossover "
                  f"(probabilitas > laju crossover)")


def mutasi_menu():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    ga = ga_terakhir
    print("\n=== DETAIL MUTASI ===")
    for i, (asal, hasil, detail) in enumerate(
            zip(ga.hasil_crossover, ga.hasil_mutasi, ga.detail_mutasi), start=1):
        if detail:
            perubahan = ", ".join(
                f"posisi {p}: '{lama}'->'{baru}'" for p, lama, baru in detail)
            print(f"  Individu {i}: {asal} -> {hasil}  ({perubahan})")
        else:
            print(f"  Individu {i}: {asal} -> {hasil}  (tidak ada mutasi)")


def generasi_baru_menu():
    if ga_terakhir is None:
        print("\nJalankan Algoritma Genetika (menu 3) terlebih dahulu.")
        return
    ga = ga_terakhir
    print("\n=== POPULASI GENERASI BARU (GENERASI KE-1) ===")
    for i, ind in enumerate(ga.populasi_baru, start=1):
        f = ga.hitung_fitness(ind)
        tanda = "  <== COCOK DENGAN TARGET!" if ind == ga.target else ""
        print(f"  Individu {i}: {ind:<15} fitness = {f}{tanda}")


# ------------------------------------------------------------------
# 4. MENU UTAMA
# ------------------------------------------------------------------
def menu_utama():
    while True:
        print("\n" + "=" * 40)
        print("=== Kamus Bahasa Daerah ===")
        print("=" * 40)
        print("1. Tampilkan Kamus")
        print("2. Cari Kata")
        print("3. Jalankan Algoritma Genetika")
        print("4. Tampilkan Populasi")
        print("5. Hasil Fitness")
        print("6. Seleksi Roulette")
        print("7. Cross Over")
        print("8. Mutasi")
        print("9. Generasi Baru")
        print("10. Keluar")
        pilihan = input("Pilih menu (1-10): ").strip()

        if pilihan == "1":
            tampilkan_kamus()
        elif pilihan == "2":
            cari_kata()
        elif pilihan == "3":
            jalankan_algoritma_genetika()
        elif pilihan == "4":
            tampilkan_populasi()
        elif pilihan == "5":
            hasil_fitness()
        elif pilihan == "6":
            seleksi_roulette_menu()
        elif pilihan == "7":
            cross_over_menu()
        elif pilihan == "8":
            mutasi_menu()
        elif pilihan == "9":
            generasi_baru_menu()
        elif pilihan == "10":
            print("\nTerima kasih telah menggunakan program. Program selesai.")
            break
        else:
            print("\nPilihan tidak valid, silakan coba lagi.")


if __name__ == "__main__":
    menu_utama()
