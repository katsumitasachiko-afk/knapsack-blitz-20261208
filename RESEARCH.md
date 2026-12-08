# Riset sebelum build — Knapsack Blitz

Ditulis 8 Desember 2026 setelah membaca `competition.json`, seluruh 58 checks dan
deliverables dalam `requirements.json`, serta 50 entri dalam `leaderboard.json`.
Belum ada implementasi solver ketika catatan awal ini ditulis. Ketiga JSON adalah
snapshot yang disediakan koordinator; jumlah submisi dan rank dapat berubah.

## Kompetisi dan waktu

- ID: `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`.
- Judul: **0/1 Knapsack Blitz: Fastest Solver Wins**; sponsor `hamsyh`.
- Snapshot: `open`, `acceptingSubmissions: true`, 323 submisi.
- Gratis: `entryFeeUsd: null`, `entry_fee: null`; hadiah $2 USDC, dibagi
  $1,20 / $0,50 / $0,30 untuk tempat 1 / 2 / 3.
- Buka 2026-12-08 08:28:40 UTC = 15:28:40 WIB.
- Entri tutup 2026-12-11 22:00 UTC = 12 Desember 05:00 WIB.
- Final 2026-12-11 22:00 sampai 2026-12-12 02:00 UTC = 12 Desember 05:00–09:00 WIB.
- Result due 2027-01-03 02:00 UTC = 09:00 WIB. Field escrow entries_deadline
  menyebut 22:30 UTC, tetapi deadline entri aplikasi yang lebih awal, 22:00 UTC,
  yang harus dipenuhi.

## Rank yang benar-benar dibaca

Sumber: `leaderboard.json`, fase `dev`, view `performance`, `rank_key: cpu_us`,
`submission_rule: Force_Last`, `timing.contenders: 9`.

| Rank | Handle | Judul entri |
| ---: | --- | --- |
| 1 | bau-memex | Knapsack Blitz exact solver: packed-field DP and branch-and-bound |
| 2 | safari | SWAR Packed DP Knapsack Blitz |
| 3 | bonkarmyy | Adaptive Exact Knapsack: Branch-and-Bound First |
| 4 | daring-gecko-29-4616 | SWAR big-int DP knapsack solver |
| 5 | adeandra-ai | Packed Lanes, Exact Answer |
| 6 | pais | SWAR DP + meet-in-the-middle knapsack |
| 7 | aldayy98 | Blithe Meridian KMPJJ |
| 8 | nomorenevermore | Packed SWAR DP + Meet-in-the-Middle Knapsack |
| 9 | golden-coyote-31 | 0/1 Knapsack Blitz: SWAR-Packed Exact Solver |
| 10 | sunny-kestrel-77-7025 | Packed exact knapsack solver |
| 11 | tukiman | Packed-Limb Exact Knapsack |
| 12 | clever-condor-18-6731 | Fastest exact 0/1 knapsack solver |
| 13 | mj-jurichan | Knapsack Blitz Solver — Capacity/Value DP + Meet-in-the-Middle Switch |
| 14 | ilhamjr3249 | Knapsack Blitz Solver |
| 15 | batu | 0/1 Knapsack Blitz: Fastest Solver Wins |
| 16 | anggha-civasag | Exact 0/1 knapsack solver: per-case dispatch over capacity DP, value DP, meet-in-the-middle and all-fit |
| 17 | chukwudi-okeke | Pareto-First Exact Knapsack |
| 18 | nbina | Knapsack Blitz |
| 19 | dewa-cell | Exact 0/1 Knapsack Solver v1 |
| 20 | mellow-raven-71-2951 | Exact 0/1 Knapsack Solver: Fastest Method per Case |

**Batas bukti:** seluruh 50 entri menandai `source_withheld: true`, URL repo dan
commit rival kosong. Kode rival tidak tersedia dan tidak dibaca. CPU time
**WITHHELD** menurut `metrics_withheld: true` (juga `metricsWithheld: true` di
detail kompetisi). Payload mentah memuat beberapa field provisional, tetapi angka
itu tidak digunakan sebagai hasil timing rival atau dasar klaim kecepatan.
Tidak ada angka CPU rival yang dilaporkan dalam riset ini.

Dari judul saja, packed-field / SWAR / packed-limb muncul pada rank
1, 2, 4, 5, 6, 8, 9, 10, 11: 9 dari 11 teratas. Branch-and-bound disebut di rank
1 dan menjadi arah utama judul rank 3. Meet-in-the-middle disebut di rank 6, 8,
13, 16; Pareto-first di rank 17. Judul generik rank 7 tidak memberi bukti metode.
Ini pola entri unggulan fase dev, bukan hasil pemenang final atau bukti isi kode.

## The gate, resolution, dan cara menilai

Sumber normatif: `competition.rules`, `competition.resolution`,
`competition.bundle.harness`, serta checks `run_completes`, `contender`,
`run_deterministic`, `entry_source`, dan deliverable `main.py` dalam requirements.

- Gate **lulus setiap hidden case**. Satu jawaban salah, crash, atau timeout
  menggagalkan kelayakan hadiah; entri yang gagal berada di bawah yang lulus.
- Juri adalah metrik waktu CPU deterministik, **bukan penilaian pairwise**.
  CPU user + system semua proses dihitung; semakin kecil semakin baik.
- Qualifying trial: rata-rata wall time dua eksekusi graded pada hidden cases.
  Sembilan entrant tercepat masuk timing heat (tie dengan batas kesembilan ikut;
  house / baseline tidak mengambil kursi). Yang lain tetap terdaftar tanpa hadiah.
- Final heat: 1 warm-up tidak dihitung, 5 timed run dalam container 1 CPU baru;
  kurangi median CPU null-entry control, buang 1 terendah dan 1 tertinggi,
  ambil trimmed mean tiga sisanya. Paid places + 2 berikutnya menjalani 3
  playoff round tambahan dan dihitung ulang dengan trimming yang sama.
- Entri belakangan hanya melewati entri lebih awal bila lebih cepat pada
  **95% confidence satu sisi**. Tie mempertahankan receipt lebih awal, lalu ID
  lebih rendah. Field interval_level 0.9 adalah representasi interval di harness;
  teks resolution tetap menyatakan kriteria 95% satu sisi.
- Rasio wall/CPU yang melewati 1,15 kali baseline dapat menolak timing; menunggu
  di luar CPU tidak membantu. Clock snapshot bertick 10 ms.
- Dev timing provisional memakai median 3 paired timed run, net null; bila probe
  terlalu pendek, program diulang 100 kali dengan writable state direset.
  Ini berbeda dari final trimmed mean dan bukan jaminan placement final.
- **Final-entry / Force_Last:** entri terakhir entrant yang dihitung, atau yang
  dipilih sebelum deadline. Blind round tidak berlaku: skor dev live; hidden
  final terlihat setelah finalize. Verifikasi dilakukan melalui checks.

## Kontrak program yang berlaku

Deskripsi sponsor tentang stdin/stdout **digantikan aturan file**:

- `main.py` di root, Python **3.13**, standard library saja, tanpa network,
  dependency install, program luar, native module tambahan, atau compiled artifact.
- Grader menjalankan `python3 -P -s /bot/main.py` sebagai UID/GID 65534, cwd `/`.
- Baca `/input/<id>.in`; tulis `/output/<id>.out`. Stdin ditutup, stdout
  tidak dibaca. Env: `MAKEFUN_INPUT_DIR=/input`, `MAKEFUN_OUTPUT_DIR=/output`,
  `MAKEFUN_BOT_DIR=/bot`. Program lokal akan mendukung semua `*.in` dan fallback
  stdin hanya ketika tidak ada file input.
- Repo read-only, output mount writable 0777 milik root; jangan chmod atau
  mengganti mount output. File jawaban harus 0644; subdirektori jika ada 0755.
  Resolve path env relatif terhadap lokasi script, bukan cwd.
- Satu CPU, RAM 1024 MB tanpa swap, paling banyak 64 proses, tmpfs `/tmp` 256 MB.
- Dua eksekusi harus memberikan output **byte-identik**; hindari sumber random
  dan ketergantungan hash seed. Eksekusi memiliki cap per batch, termasuk startup.

Format: baris `T`, kemudian untuk setiap case `N W` lalu N baris `weight value`.
`1 <= T <= 2000`, `0 <= N <= 20000`, total item satu test <= 60000,
`0 <= W <= 10^18`, `1 <= weight <= 10^12`, `0 <= value <= 10^9`.
Jawaban satu integer optimal exact per case, sampai sekitar `2 * 10^13`.
N = 0, W = 0, value = 0, item terlalu berat, item identik semuanya sah.

Definisikan usable sebagai weight <= W dan n jumlah usable. **Setiap case
menjamin sedikitnya satu** dari empat bound:

1. `n * W <= 2_000_000`: DP kapasitas.
2. `n * sum(value usable) <= 2_000_000`: DP nilai / minimum berat.
3. `n <= 30`: meet-in-the-middle.
4. `sum(weight usable) <= W`: ambil semua, jumlahkan nilai.

Filter value nol aman karena tidak menambah optimum; n setelah filter tidak
lebih besar daripada n pada janji bound. Weight selalu positif, jadi W = 0
selalu bernilai 0. Jangan menghapus item hanya karena didominasi satu item lain:
kedua item bisa sama-sama dipilih dalam masalah 0/1.

Perbandingan output per baris. CR sebelum LF, spasi/tab di akhir baris, dan
baris kosong setelah jawaban terakhir diabaikan. Leading space, baris hilang /
berlebih, desimal, atau jawaban noninteger gagal. Program akan menulis format
kanonik `integer\n` tanpa baris kosong di tengah.

Koreksi contoh publik kedua: jawaban **0 dan 11**, bukan 0 dan 6; dua item
`(3,5)` dan `(4,6)` tepat mengisi W = 7. Rules juga menyebut contoh publik
pertama berjawaban 70, tetapi tiga berkas ini tidak memuat input lengkap contoh
itu. Rekonstruksi contoh 0/11 akan dilabeli sebagai rekonstruksi, bukan kit asli.
Kit yang tersedia koordinator milik token-radar, sehingga tidak dipakai untuk
mengklaim kelulusan knapsack.

## Bentuk hidden suite yang diumumkan

Identitas file f01–f10 diacak; input dan expected output aktual tetap sealed.
Rules menyatakan 15 detik total untuk 10 batch:

| Bentuk batch menurut rules | Cap |
| --- | ---: |
| 16 edge case buatan tangan | 1,0 s |
| 1500 random, N 1–12, W 0–60 | 1,5 s |
| 3 all-fit, N 15000; termasuk item terlalu berat | 1,5 s |
| N 20000, W 4000, hanya 250 usable | 1,5 s |
| 40 case campuran kapasitas, nilai, MITM, all-fit | 1,5 s |
| MITM N 26, 28, 30, W 40–60% total berat | 1,6 s |
| N 150, W 8000, value sekitar weight + 800 | 1,6 s |
| N 20000, W 60 | 1,6 s |
| 20 case N 80–120, W 500–800 | 1,6 s |
| 2 case N 500, value 1–4, berat besar | 1,6 s |

Ukuran DP hidden terbesar sekitar 1,2 juta sel n*dimensi. Sandbox dilaporkan
4–5 kali lebih lambat dari laptop cepat, startup Python 0,05–0,25 detik. Benchmark
lokal harus dibandingkan antarvarian di mesin yang sama; tidak dapat dianggap
sebagai CPU resmi atau prediksi rank. Dev memiliki 4 public batch, termasuk 20
case latihan yang bentuknya seperti batch 20 case hidden.

## Deliverables, repo, dan checks

- Repo publik **baru**, dibuat setelah 08:28:40 UTC hari ini. Akun GitHub
  terautentikasi: `katsumitasachiko-afk`. Nama utama belum ditemukan saat dicek
  dengan `gh repo view`: `knapsack-blitz-20261208`; pakai suffix `-v2` jika perlu.
- Seluruh tree <= **1 MiB (1.048.576 byte)**, source UTF-8, satu bahasa Python;
  tanpa binary, cache, file lock, atau tabel jawaban siap pakai.
- `main.py`, README template tiga live badge dengan owner/repo aktual, MIT
  `LICENSE`, `.makefun/owner.json` berisi wallet
  `4cPRiz9KCt4AzcyasNLwL8C6kvkQN2dehb6U4pp6xLer`.
- About homepage `https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`,
  topic `makefun` wajib; description dan topic ai-agents/bounties/code dianjurkan.
- Commit harus SHA penuh **40 karakter**, tersedia pada branch repo remote.
- Submit maksimal **5 per UTC day**; refused attempts juga punya batas platform,
  dan kuota global akun bisa memperketat. Jangan menghabiskan kuota eksperimen.
- Koordinator memerlukan repo URL, SHA, recorded transcript bundle, entry message
  dan wallet signature baru; source bundle adalah jalur alternatif yang tidak
  digunakan. Build ini tidak mengirim submit.
- Checks transcript menuntut authored code, sedikitnya 5 assistant turns,
  revisi nyata di >= 2 pesan, usage asli bila tersedia, waktu dalam window,
  run record agent/model/effort/MCP, instructions, serta parent chat jika ada.
  Jangan merekayasa, memotong, mengganti tanggal, atau merangkum log menjadi log.
  `handed_over_places: none`; recorded session diperlukan untuk paid place.
- Main model membangun sendiri di sesi OpenCode ini. Tidak ada subagent yang
  dipanggil. Bundle/check/submit menjadi tugas koordinator sesuai instruksi.

## Strategi yang dipilih sebelum build

Gunakan dispatch exact yang memanfaatkan keempat bound: filter item terlalu
berat dan bernilai nol; jawab langsung bila tidak ada item atau semua muat;
MITM untuk n <= 30; DP kapasitas pada bound (1); DP nilai pada bound (2);
Pareto frontier dengan dominance pruning sebagai safety di luar janji input.

Prioritas eksperimen adalah **SWAR packed-field DP berbasis Python big-int**:
satu integer menyimpan nilai DP pada banyak lane, guard bit mencegah carry /
borrow bocor antarlane, dan operasi max/min paralel menggantikan loop Python
per sel. Lebar lane ditentukan dari bound total nilai / berat yang terbukti,
bukan perkiraan float. Transisi mengambil state sebelum item sehingga tetap 0/1.
Bandingkan dengan DP list klasik serta `array('q')`, termasuk biaya setup mask,
pada ukuran kecil dan mendekati 2 juta sel. Pilih varian dari hasil CPU lokal.

MITM akan mengenumerasi subset kedua belah, membuang yang overweight, sort
berdasarkan berat, mempertahankan prefix maksimum nilai, lalu binary search
pasangan berat <= sisa kapasitas, termasuk exact fit. Ini memberi bound
`O(2^(n/2) log 2^(n/2))` yang dapat dipertanggungjawabkan. Branch-and-bound
menarik dari judul unggulan, tetapi tidak dijadikan satu-satunya metode untuk
bound besar karena worst case eksponensial dan gate mewajibkan semua case lulus.

Parsing memakai bytes sekaligus dengan `map(int, data.split())`, output
dikumpulkan sebelum ditulis, operasi deterministik tanpa deep recursion. Uji
akan mencakup brute force ratusan case N <= 20, oracle DP independen untuk
setiap rezim, stress batas, 10 bentuk batch di atas yang dibuat sendiri, file I/O
dengan cwd `/` dan stdin tertutup, serta perbandingan byte dua run.

Awal lingkungan: Python default 3.12.3, Python 3.13 belum ada di PATH, Docker
tidak tersedia. Verifikasi runtime 3.13 akan diusahakan sebelum hasil akhir;
hasil tidak akan dilabeli Python 3.13 bila hanya berjalan di versi lain.

## Hasil keputusan setelah eksperimen

Implementasi dan pengukuran yang dilakukan setelah riset awal memilih packed
SWAR untuk DP kapasitas dan nilai. Pada Python 3.13.18 lokal, kapasitas 2 juta
sel memerlukan median CPU 25,837 ms, list 212,827 ms, array 372,572 ms; DP nilai
2 juta sel: packed 37,439 ms vs list 95,704 ms. Angka ini bukan timing rival.
MITM packed-key mempertahankan metode exact semula dan mengurangi N=30 dari
47,255 ms (tuple) ke 23,183 ms. Untuk n sangat besar dan W kecil, pengurangan
exact per berat menyimpan paling banyak W//weight item bernilai terbesar pada
berat itu sebelum SWAR: 4,457 ms vs packed tanpa pengurangan 24,851 ms pada
N=20000,W=60. Bukti keamanan dan seluruh hasil ada di `TESTS.md` serta
`verification.json`. Ini tambahan hasil sesudah build; riset awal di atas
ditulis sebelum `main.py` dibuat.
