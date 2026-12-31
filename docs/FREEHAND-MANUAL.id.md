# Freehand DG: gambaran umum dan panduan

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Panduan ini memiliki empat bagian: apa itu Freehand DG, fitur tambahan edisi Windows, beberapa alur kerja yang disarankan, dan catatan singkat pemecahan masalah. Panduan mendeskripsikan FreeHand upstream v0.2.2 dan Freehand DG 0.2.2-win.4. Untuk mengganti bahasa panduan, buka **Pengaturan → Tampilan → Bahasa**, pilih satu dari dua puluh bahasa (Inggris, Ibrani, Tionghoa Sederhana, Tionghoa Tradisional, Prancis, Jerman, Italia, Jepang, Rusia, Spanyol, Korea, Portugis Brasil, Polandia, Belanda, Indonesia, Turki, Ukraina, Vietnam, Arab, dan Hindi), lalu buka kembali **Bantuan → Panduan Freehand DG** (F1).


> Undo dan rewind pemulihan berkas melindungi berkas yang telah diabaikan ketika aturan pengabaian Git atau cabang berubah. Keluaran Changes default tidak mengekspos isinya. Checkpoint historis tanpa bukti memadai mempertahankan berkas ambigu atau menolak pemulihan; tidak adanya akhir giliran menyebabkan pemulihan ditolak. Cadangkan berkas Anda dan periksa perubahan yang diusulkan sebelum memulihkan. Pemulihan berkas ditolak sebelum mengubah berkas atau riwayat percakapan jika checkpoint atau konten tersimpan yang diperlukan tidak tersedia. Checkpoint dapat bergantung pada objek Git dalam proyek Anda yang dapat hilang selama pembersihan repositori; checkpoint bukan cadangan. Waktu tunggu checkpoint Windows dibatasi sepuluh detik. Snapshot baru melewati unduhan parsial umum dan berkas individual di atas 10 MiB. Anggaran gabungan konten yang berubah adalah 100 MiB per giliran; ruang disk yang tidak memadai atau anggaran giliran terlampaui dapat menyebabkan giliran tanpa checkpoint yang dapat dipulihkan. Setiap sesi menyimpan hingga 100 checkpoint, dan riwayat berkas kedaluwarsa setelah 30 hari tanpa checkpoint baru atau akhir giliran tercatat. Commit pesan yang masih ada tidak membuktikan bahwa checkpoint kedaluwarsa atau dibuang masih mencakup pemulihan berkas. Riwayat Undo bukan cadangan. Checkpoint selesai yang telah digunakan secara sah melalui pemulihan berhasil tidak lagi menghalangi Undo sehat berikutnya. Jika riwayat pemulihan tidak dapat diselesaikan, pemulihan berkas selanjutnya ditolak; berkas atau riwayat percakapan mungkin sudah berubah. Periksa ruang kerja dan riwayat sebelum Undo berikutnya; jangan ulangi pemulihan. Push biasanya menargetkan nama cabang saat ini pada remote terpilih, bahkan saat cabang melacak cabang bernama berbeda. Pengaturan upstream atau pelacakan eksplisit dipatuhi. Konfirmasi push dan pull request menampilkan tujuan push yang tepat, sedangkan Pull menampilkan cabang yang dilacak.

## Daftar isi

1. [Apa itu Freehand DG](#1-apa-itu-freehand-dg)
2. [Freehand DG untuk Windows](#2-freehand-dg-untuk-windows-adadpfreehand-dg)
3. [Alur kerja yang disarankan](#3-alur-kerja-yang-disarankan)
4. [Pemecahan masalah](#4-pemecahan-masalah)

---

## 1. Apa itu Freehand DG

Logo dianimasikan ketika jendela terbuka dan ketika Anda memulai percakapan baru. Jika Windows meminta pengurangan gerakan, logo statis ditampilkan sebagai gantinya. Untuk memeriksa preferensi ini, buka Pengaturan Windows → Aksesibilitas → Efek visual → Efek animasi.

Freehand DG adalah versi komunitas Windows dari FreeHand oleh ADADP, harness agen dari Microsoft Research. Freehand memberi model mutakhir deskripsi singkat lingkungannya (sekitar 200 kata), satu alat (`bash`), serta kendali atas konteksnya sendiri. Anda meminta sesuatu, dan model memutuskan cara melakukannya: berkas yang perlu dibaca, perintah yang perlu dijalankan, dan apa yang disimpan dalam memorinya.

Anda dapat menggunakan desktop DG, browser, dan CLI bawaan dalam tiga cara. Ketiganya berbagi sesi dan pengaturan ketika diluncurkan dengan direktori data DG yang sama. Gunakan `freehand.exe` bawaan DG jika Microsoft FreeHand juga berada pada PATH:

- **Aplikasi desktop:** jendela dengan percakapan di samping panel **Berkas**, **Perubahan**, **Git**, dan **Pratinjau**, serta laci terminal.
- **Antarmuka browser:** jalankan `freehand web` untuk membuka antarmuka yang sama dalam browser pada `127.0.0.1`.
- **Antarmuka terminal:** jalankan `freehand` di folder proyek. `freehand -p "task"` menjalankan satu tugas tanpa interaksi.

### Cara kerja percakapan

```mermaid
flowchart TD
    U["Anda: permintaan dalam percakapan"] --> C["Freehand DG menambahkan konteks: folder, OS,<br/>AGENTS.md, daftar skill, nama server MCP"]
    C --> M["Model"]
    M -- "menjalankan perintah bash" --> B["Shell: berkas, git, pengujian, build"]
    B -- "freehand mcp call" --> X["Server MCP"]
    B -- "membaca SKILL.md" --> S["Skill"]
    X --> B
    S --> B
    B -- "keluaran" --> M
    M -- "balasan" --> R["Hasil: jawaban, berkas yang berubah, diff"]
    R --> U
```

- **Folder dan proyek.** Bilah samping mencantumkan **Proyek**, folder yang pernah Anda kerjakan, masing-masing dengan sesinya. **Percakapan** berisi sesi tanpa proyek yang bekerja di folder buatan Freehand DG di bawah `~/.freehand-dg/workspaces/`. Saat pertama bekerja dalam sebuah folder, Freehand DG bertanya *"Apakah Anda memercayai berkas dalam folder ini?"*. Jawaban hanya menentukan apakah `AGENTS.md` dan skill proyek folder itu diberikan kepada model.
- **Model dan layanan.** Anda dapat masuk dengan paket ChatGPT atau menggunakan kunci API. Layanan mencakup OpenAI, Anthropic, GitHub Copilot (eksperimental), Amazon Bedrock, Azure, Google Vertex AI, endpoint kompatibel OpenAI, dan gateway. `/model` atau chip model di samping tombol kirim mengganti model. Pengaturan → **Model** mengelola koneksi tersimpan.
- **Alat.** Model memiliki satu alat, `bash`, dan membangun apa yang dibutuhkannya dari alat itu. Model menjangkau server MCP dengan `freehand mcp tools` dan `freehand mcp call`.
- **Skill.** Skill adalah folder dengan `SKILL.md`. Model melihat nama, deskripsi, dan path setiap skill, serta membaca berkas saat tugas cocok. Mengetik `/NAME` meminta model menggunakan skill tersebut.
- **AGENTS.md.** `~/.freehand-dg/AGENTS.md` milik Anda dan berkas `AGENTS.md` dari folder tepercaya ditambahkan ke pesan pertama.
- **Tanpa prompt persetujuan.** Freehand DG tidak memiliki sandbox, dan tidak ada yang meminta izin sebelum perintah dijalankan. Perintah berjalan dengan hak akun Anda. Pertahankan batas di sekitar Freehand DG, misalnya kontainer atau VM untuk kode yang tidak Anda percayai. Hook `pre_bash` di `config.json` dapat menolak perintah, dan Undo dapat memulihkan berkas.

### Kemampuan utama

- Balasan streaming, menghentikan dengan **Esc**, dan mengirim pesan saat model bekerja. Pesan tersebut masuk ke langkah berikutnya, atau mengarahkan balasan yang sedang ditulis dengan model GPT-6 di OpenAI.
- Undo dan rewind. Sebelum setiap pesan Anda, snapshot berkas dibuat, dan **Batalkan perubahan ini** atau `/undo` memulihkannya. Pemulihan memerlukan checkpoint valid yang tersedia dan konten tersimpan.
- Diff perubahan sejak pesan terakhir Anda, dengan **Komentar / umpan balik** pada berkas. Komentar masuk ke draf, bukan langsung ke model.
- Git di aplikasi: status, diff, stage, commit, cabang, fetch, pull, push, dan pull request melalui `gh`.
- Worktree, terminal terintegrasi, serta pratinjau berkas dan situs lokal.
- Sesi: cari, ganti nama, sematkan, arsipkan, ekspor sebagai halaman web, dan sampah yang dapat dipulihkan.
- Baru di v0.1.4: matematika dalam balasan dirender lebih baik, Anda dapat menelusuri dan menggeser antargambar di pratinjau, dan Undo serta rewind mempertahankan edit Anda sendiri. Sesi ACP (`freehand acp`) memungkinkan editor dan alat lain mengendalikan Freehand DG dengan server MCP per sesi. Ini juga berfungsi pada versi Windows sejak win.2. Antarmuka browser tidak lagi menyimpan token login dalam cookie: halaman menghapusnya dari alamat dan mengirimnya dalam header (upstream #289).

### Simpan percakapan sebelum mengirim pesan

Klik judul percakapan baru, tekan **F2**, atau gunakan `/rename` untuk menamainya sebelum mengirim apa pun. Ini menyimpannya secara lokal tanpa mengirim pesan. Jika worktree Git baru diantrekan, hapus pilihan itu sebelum menamai percakapan tanpa mengirim.

Beri judul percakapan atau sematkan. Percakapan akan muncul di bagian biasanya pada bilah samping, dan Anda dapat menemukannya dalam **Cari** atau **Buka Lokasi Mana Saja**. Percakapan kosong yang tidak disentuh tetap di luar riwayat. Percakapan terarsip tetap muncul dalam pencarian. Percakapan **Tanpa proyek** mempertahankan folder kerja aslinya saat Anda menyalin atau memindahkan isinya ke proyek; untuk membuka folder itu, gunakan **Berkas → Tindakan folder → Buka folder kerja**.

### Bagian pengaturan

| Bagian | Kegunaannya |
|---|---|
| Umum | Perilaku percakapan, editor yang membuka berkas, notifikasi, dan, pada versi Windows, minimalkan ke baki saat ditutup, **Peluncuran** (mulai dalam jendela maksimal atau layar penuh) dan **Pembaruan** (pemeriksaan dan unduhan otomatis) |
| Tampilan | Tema (Sistem, Terang, Gelap, dan pada versi Windows CAB Parchment serta Omarchy), jenis huruf, kepadatan, bahasa (dua puluh bahasa) |
| Pintasan | Ubah tombol untuk tindakan umum |
| Model | Model dan koneksi default, serta login |
| Konteks | Peringkasan otomatis opsional untuk percakapan panjang (nonaktif secara default) |
| Server MCP | Tambahkan, periksa, dan hapus server MCP |
| Skill | Skill Anda: instal, impor, tulis, edit, hapus |
| GitHub | Versi Windows: gh, Git for Windows, login GitHub, server MCP GitHub |
| Penggunaan | Perkiraan biaya dari penggunaan token |
| Ruang kerja | Folder yang dibuat Freehand DG untuk percakapan tanpa proyek |
| Sampah | Percakapan yang dihapus |
| Tentang | Versi dan kesehatan layanan, serta (versi Windows) **Apa yang baru** |
| Panduan Freehand DG | Versi Windows: membuka panduan ini dalam jendelanya sendiri |

### Tombol dan perintah garis miring

| Tombol (aplikasi desktop / browser) | Tindakan |
|---|---|
| `Ctrl+N` | Sesi baru |
| `Ctrl+O` (aplikasi desktop) | Buka folder |
| `Ctrl+K` | Buka lokasi mana saja / cari sesi |
| `Ctrl+B` | Tampilkan atau sembunyikan bilah samping |
| `Ctrl+,` | Pengaturan |
| `Ctrl+F`, `Ctrl+G` | Cari dalam percakapan, kecocokan berikutnya |
| `Alt+1` … `Alt+3` (aplikasi desktop) | Panel Berkas, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Kirim / baris baru / antrekan tindak lanjut |
| `Esc` | Hentikan model |

| Perintah garis miring | Tindakan |
|---|---|
| `/new`, `/resume`, `/rename` | Mulai, lanjutkan, atau beri nama sesi |
| `/model`, `/effort` | Ganti model atau tingkat upaya penalaran |
| `/diff`, `/undo` | Lihat perubahan, pulihkan berkas |
| `/mcp`, `/skills` | Buka pengaturan Server MCP atau Skill |
| `/login`, `/settings`, `/help` | Masuk, buka pengaturan, daftar perintah |
| `/NAME` | Minta model menggunakan skill bernama NAME |

Antarmuka terminal memiliki lebih banyak tombol dan perintah, seperti `/init`, `/review`, dan `/export`. Daftarnya ditampilkan oleh `?` dan `/help`.

---


## 2. Freehand DG untuk Windows (adadp/freehand-dg)

> Freehand DG adalah edisi Windows proyek FreeHand Microsoft, yang dikelola secara independen oleh ADADP AI LTD. ADADP tidak berafiliasi dengan Microsoft. Microsoft tidak mensponsori atau mendukung edisi ini.

Microsoft FreeHand mendukung macOS dan Linux. [Pratinjau v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0)-nya juga menawarkan penginstal desktop Windows x64 native resmi, CLI, dan antarmuka browser. Lihat [panduan Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Membangun dari sumber bersifat opsional.

Freehand DG 0.2.2-win.4 adalah edisi Windows independen berdasarkan upstream v0.2.2. Kedua edisi native menggunakan Git for Windows tanpa WSL. DG menambahkan Delivery Guard opsional, bukti pengiriman yang dapat diverifikasi dan catatan persetujuan manusia, antarmuka dua puluh bahasa dengan dukungan kanan-ke-kiri untuk Ibrani dan Arab, tema tambahan, panduan yang dilokalkan, serta peningkatan desktop Windows dan updater sendiri. Laporkan masalah DG ke [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues); laporkan masalah Microsoft FreeHand ke proyek upstream.

**Penting untuk pemutakhiran:** Freehand DG 0.2.2-win.4 menggunakan `%USERPROFILE%\.freehand-dg`, terpisah dari `%USERPROFILE%\.freehand` Microsoft FreeHand. Pemutakhiran dari rilis DG lama memulai profil data baru kecuali direktori home baru sudah ada. Percakapan, draf, skill, pengaturan, dan data login lama tidak dipindahkan atau dihapus. Hanya bahasa dan tema desktop tersimpan yang dibawa ke home DG default yang belum ada; pengaturan home baru yang sudah ada dan profil override eksplisit tidak ditimpa. Daftar percakapan kosong tidak berarti data hilang. Pertahankan folder lama dan cadangan. `FREEHAND_HOME` eksplisit mengesampingkan default; jangan arahkan kedua edisi ke folder data yang sama. Katalog bersama `~/.agents/skills`, Windows Credential Manager, dan kredensial Git/GitHub eksternal tidak diisolasi oleh folder ini; profil nondefault eksplisit tidak menemukan skill bersama.

**Sebelum pemutakhiran dari 0.1.6-win.4:** Saat menggunakan instalasi DG asli dan profil data aslinya, ekspor percakapan yang ingin Anda baca nanti sebagai HTML (termasuk ringkasan tanda terima host). Untuk bukti Delivery Guard tersegel, gunakan Bukti → Ekspor secara terpisah untuk menyimpan laporan Markdown. Ini salinan referensi, bukan profil yang dapat diimpor atau jurnal tanda terima lengkap. Tinjau sebelum berbagi. Keluar dari kedua edisi dan simpan cadangan pribadi folder data lama serta preferensi desktop DG. Jangan salin `auth.json`, kredensial, atau seluruh folder lama ke profil baru, atau arahkan kedua edisi ke home yang sama. Untuk rollback, keluar dari DG dan pulihkan penginstal lama yang terverifikasi pada lokasi aslinya; pertahankan kedua folder data dan gunakan home lama asli hanya setelah memastikan Microsoft FreeHand tidak menggunakannya. Jika akses data lama dibutuhkan setelah pemutakhiran, pertahankan data asli dan verifikasi pemulihan pada salinan terpisah terlebih dahulu. Lihat [pemeriksaan koeksistensi dan pemulihan](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) untuk skenario yang diuji.

### Instal

1. **Git for Windows diperlukan.** Instal dari pilihan Setup opsional atau ikuti [Siapkan Git for Windows](#siapkan-git-for-windows-wajib) di bawah.
2. **Unduh** `Freehand-DG-Windows-<version>-x64-Setup.exe` (rilis sebelum 0.1.6-win.4 menggunakan `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) dan `SHA256SUMS.txt` dari [rilis terbaru](https://github.com/adadp/freehand-dg/releases/latest).
3. **Periksa unduhan:** jalankan `Get-FileHash .\Freehand-*-Windows-*.exe` di PowerShell dan bandingkan hash dengan baris untuk berkas itu dalam `SHA256SUMS.txt`.
4. **Jalankan penginstal setelah verifikasi.** Bahkan penginstal yang ditandatangani secara digital dapat memicu SmartScreen. Verifikasi status penandatanganan, penerbit, dan checksum yang diharapkan pada rilis GitHub; hentikan jika tidak cocok. Setup menawarkan instalasi per pengguna dan memungkinkan pemilihan folder. Dalam 0.2.2-win.4, instalasi baru per pengguna menggunakan `%LOCALAPPDATA%\Programs\freehand-dg` secara default. Pemutakhiran mempertahankan folder instalasi DG valid yang terpisah. Jangan pernah memilih direktori `freehand-desktop` Microsoft. Jika Setup melaporkan instalasi campuran atau registrasi lama yang belum diselesaikan, berhenti dan dapatkan panduan pemulihan; jangan hapus kedua profil. Selesaikan pekerjaan aktif dan keluar dari Freehand DG; layanan latar belakangnya dapat tetap aktif hingga tidak sibuk. Setup dan uninstaller menolak saat executable atau backend DG sendiri berjalan, alih-alih memaksanya berhenti.
5. **Mulai Freehand DG** dari menu Start setelah Git for Windows siap, lalu masuk. (Instalasi yang diperbarui dapat mempertahankan pintasan yang dikelola saat ini jika nama baru ditempati.)

### Siapkan Git for Windows (wajib)

Freehand DG menggunakan **Git** dan **Git Bash** untuk repositori, pelacakan perubahan berkas, dan perintah shell. Git for Windows diperlukan agar Freehand DG bekerja dengan benar. Pilihan instalasi Git opsional yang tidak dicentang di halaman akhir Setup muncul pada instalasi baru ketika Git belum tersedia. Jika muncul, selesaikan Freehand DG Setup, selesaikan penginstal Git sendiri, lalu mulai Freehand DG dari Start. Menggunakan entri `Git.Git` WinGet dengan sumber `winget` resmi, pilihan interaktif, dan tanpa pemutakhiran otomatis. WinGet adalah katalog yang dikelola Microsoft, bukan oleh proyek Git for Windows. Jika WinGet tidak tersedia, gunakan [unduhan resmi Git for Windows](https://git-scm.com/download/win). Pembatalan, mode offline, dan melewati pilihan tidak membatalkan instalasi Freehand DG. Instal Git sebelum menggunakan Freehand DG. Jika Git sebagian terkonfigurasi, ikuti petunjuk di bawah alih-alih menginstal ulang tanpa pertimbangan.

Ketika Git Setup menampilkan banyak pilihan, ikuti rekomendasi berikut. Opsi mungkin sedikit berbeda menurut versi penginstal; lihat [referensi pengaturan GUI resmi](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Halaman Setup | Pilihan yang disarankan | Alasan |
|---|---|---|
| Tujuan / komponen | Pertahankan lokasi Git for Windows biasa dan komponen default, termasuk Git Bash. Pintasan, Git GUI, asosiasi berkas, dan Git LFS adalah pilihan pribadi. | Deteksi standar berfungsi; bash WSL bukan pengganti. |
| Editor default | Nano, atau Visual Studio Code / editor pilihan Anda jika telah terinstal. | Pilih editor yang dapat digunakan untuk pesan commit; Vim tidak wajib. |
| Nama cabang awal | Ganti dengan `main`. | Hanya memengaruhi repositori baru; cabang yang ada tidak berubah. |
| PATH | **Git from the command line and also from 3rd-party software** (opsi tengah, diperlukan agar Freehand DG andal). | Freehand DG membutuhkan `git.exe` di PATH; hindari mengganti perintah sistem Windows secara global dengan alat Unix. |
| Executable SSH | OpenSSH bawaan. | Berfungsi tanpa penyiapan SSH terpisah. Konfigurasi SSH terkelola yang ada dapat menggunakan OpenSSH eksternal sebagai gantinya. |
| Transport HTTPS | Pustaka Native Windows Secure Channel (Schannel); OpenSSL juga didukung. | Menggunakan kepercayaan sertifikat Windows, terutama bermanfaat pada PC terkelola. Jangan pernah menonaktifkan verifikasi TLS. |
| Akhir baris | Checkout apa adanya, commit akhir baris gaya Unix (disarankan untuk kode lintas platform). | Hindari konversi tak disengaja; selalu patuhi `.gitattributes` dan kebijakan proyek repositori. |
| Terminal Git Bash | MinTTY (default), atau konsol Windows jika Anda lebih suka. | Ini memengaruhi jendela Git Bash interaktif Anda, bukan terminal internal Freehand DG. |
| Perilaku default `git pull` | Hanya fast-forward (disarankan). | Jika cabang menyimpang, Git berhenti dan meminta Anda memutuskan; tidak diam-diam menggabungkan atau melakukan rebase. |
| Pembantu kredensial | Git Credential Manager. | Login aman berbasis browser jika diperlukan. GitHub CLI terpisah dan opsional; jangan pernah menempel rahasia ke obrolan. |
| Opsi tambahan / eksperimental | Aktifkan cache sistem berkas; biarkan symlink nonaktif kecuali proyek secara eksplisit memerlukannya dan host mendukung. Biarkan opsi eksperimental pada default. | Hindari perubahan Windows tambahan dan persyaratan izin. |

Tutup dan buka lagi terminal setelah Git Setup. Dalam **PowerShell baru**, periksa:

```powershell
git --version
where.exe git
```

Lalu buka **Git Bash** dari Start dan jalankan:

```bash
bash --version
git --version
```

Keduanya harus mengembalikan versi. Jika PowerShell tidak menemukan Git, buka ulang penginstal Git dan pilih opsi PATH tengah atau tanyakan administrator Anda. Jika Git Bash tidak tersedia, instal distribusi Git for Windows normal. Mulai ulang Freehand DG dan periksa **Pengaturan → GitHub → Alat**. Patuhi kebijakan instalasi dan keamanan yang disetujui organisasi. Pengaturan Git, repositori, kredensial, dan instalasi Git yang ada tidak diubah atau dihapus oleh Setup Freehand DG atau uninstallernya.

### Cara pembaruan sampai kepada Anda

Pemeriksaan otomatis rilis Microsoft baru (`watch-upstream`) saat ini dinonaktifkan. Setelah ADADP memublikasikan rilis DG di GitHub, aplikasi desktop dapat memeriksa dan mengunduhnya sesuai pengaturan Anda.

```mermaid
flowchart TD
    RL["ADADP memublikasikan rilis Freehand DG di GitHub"]
    RL --> A["Aplikasi memeriksa senyap 15 dtk setelah mulai<br/>dan setiap jam (jika sakelar aktif),<br/>atau di Bantuan → Periksa Pembaruan…"]
    A --> Q{"Rilis<br/>lebih baru?"}
    Q -- "tidak" --> Z["Tidak ada yang ditampilkan<br/>(jendela pembaruan menyatakan mutakhir)"]
    Q -- "ya" --> D{"Unduhan latar<br/>belakang aktif?"}
    D -- "tidak" --> AV["Pemberitahuan: Pembaruan tersedia.<br/>Unduh"]
    AV --> V
    D -- "ya" --> V["Unduh senyap, periksa SHA-512<br/>dari latest.yml"]
    V --> RS["Pemberitahuan: Pembaruan siap.<br/>Mulai ulang untuk memperbarui"]
    RS --> IN["Diinstal saat mulai ulang atau keluar,<br/>setelah layanan latar belakang dapat berhenti"]
    IN --> WN["Peluncuran pertama versi baru:<br/>Apa yang baru terbuka sekali"]
```

Aplikasi hanya membaca rilis dari adadp/freehand-dg, tidak pernah dari feed rilis Microsoft. Sejak 0.1.5-win.3, pembaruan seperti aplikasi desktop lain: memeriksa dan mengunduh secara senyap serta menampilkan pemberitahuan kecil di atas footer bilah samping saat pembaruan siap; **Mulai ulang untuk memperbarui** menginstalnya, dan dapat juga menginstal saat keluar dari Freehand DG. Pengaturan → **Umum** → **Pembaruan** memiliki dua sakelar (**Periksa pembaruan secara otomatis**, **Unduh pembaruan secara otomatis di latar belakang**), keduanya aktif secara default. Bantuan → **Periksa Pembaruan…** membuka jendela pembaruan, yang menampilkan pemeriksaan, versi baru dan catatannya, progres unduhan, serta **Mulai ulang untuk memperbarui**.

Jika unduhan otomatis nonaktif, pemberitahuan menampilkan **Pembaruan tersedia** dan menawarkan **Unduh**. Dalam jendela pembaruan, **Nanti** menyimpan pembaruan yang diunduh untuk peluncuran atau keluar berikutnya. Setelah pembaruan, jendela **Apa yang baru** terbuka sekali dengan sendirinya: jendela yang sama dengan **Bantuan → Apa yang baru**, dengan setiap rilis di kiri dan yang terbaru dipilih (lihat tabel di bawah).

### Menutup Freehand DG dan memperbarui dengan aman

- **Minimalkan** (`–`) mempertahankan Freehand DG di taskbar. **Tutup** (`X`) menyembunyikan jendela di baki sistem secara default.
  Klik ikon baki untuk mengembalikannya. Jika Anda menonaktifkan **Minimalkan ke baki saat ditutup** dalam Pengaturan → **Umum**,
  penutupan jendela terakhir membuat aplikasi desktop keluar.
- **Berkas → Keluar sepenuhnya dari Freehand** (Ctrl+Q) atau keluar penuh dari menu baki menyimpan draf dan menghentikan layanan lokal yang tidak sibuk. Jika pekerjaan atau terminal terintegrasi sedang berjalan, selesaikan dahulu. Menutup jendela secara biasa membuat layanan tetap berjalan.
- Secara default, layanan berhenti setelah **10 menit tanpa aktivitas**. Hitung mundur tidak berjalan selama tugas percakapan
  atau terminal berjalan, atau selama halaman Freehand DG masih mendengarkan pembaruan, termasuk pada tab browser lain.
  Menutup jendela desktop tidak memulai hitung mundur sepuluh menit tetap.
- Sebelum memperbarui, selesaikan tugas aktif, simpan draf dan pekerjaan terminal, hentikan terminal yang berjalan ketika selesai,
  dan tutup halaman Freehand DG lainnya. Untuk pembaruan dalam aplikasi, pilih **Mulai ulang untuk memperbarui**. Pembaruan yang diunduh juga dapat
  diinstal saat keluar. Freehand DG menunda instalasi jika layanan sibuk atau tidak dapat dihentikan dengan aman.
- Untuk pemutakhiran mandiri, gunakan **Berkas → Keluar sepenuhnya dari Freehand** atau **Keluar sepenuhnya dari Freehand** pada baki sebelum menjalankan penginstal. Jika tertulis
  Freehand DG masih berjalan, tunda pemutakhiran, periksa jendela atau halaman terbuka dan pekerjaan aktif, serta beri
  layanan latar belakang waktu untuk berhenti sendiri. Jangan menutup paksa proses untuk melewati prompt.
- **Memperbarui ke edisi berbasis 0.2.0:** baca pemberitahuan home terpisah di awal bagian ini sebelum memperbarui. Profil data lama tidak dimigrasikan otomatis.
- **Instalasi lama.** Penginstal berganti nama di 0.1.6-win.4. Jika menggunakan 0.1.6-win.2 atau sebelumnya, cadangkan profil lama terlebih dahulu, lalu unduh, verifikasi, dan jalankan penginstal DG terbaru secara manual.

### Kekhususan port native

- **Git Bash.** Perintah model, `!commands`, dan hook berjalan pada `bash.exe` Git for Windows. `bash.exe` WSL tidak pernah digunakan. Path Windows terlihat seperti `/c/...` di dalam shell tersebut.
- **ConPTY.** Terminal terintegrasi menggunakan ConPTY Windows native upstream, tanpa pywinpty. Mengikuti `FREEHAND_TERMINAL_SHELL`, lalu `SHELL` yang didukung, Git Bash, PowerShell, dan terakhir cmd. Terminal yang dioperasikan pengguna ini berbeda dari alat Git Bash agen.
- **ACP.** `freehand acp` berjalan pada Windows seperti pada Linux dan macOS: JSON-RPC melalui stdin dan stdout. Pipe Windows tidak dapat dipantau, sehingga thread latar belakang membaca stdin, dan penulisan memblokir. Python di Windows tidak memiliki socket Unix, sehingga broker yang memungkinkan perintah `freehand mcp` model menjangkau server MCP sesi mendengarkan pada port loopback dan setiap permintaan membawa rahasia yang disimpan dalam folder sesi sendiri. Server tersebut dimulai tersembunyi dalam grup prosesnya sendiri dan dihentikan dengan `taskkill /T`.
- **Konsol tersembunyi.** Proses latar belakang (git, bash, hook, server MCP) dimulai tanpa konsol, sehingga tidak ada jendela berkedip. Sejak win.2, peluncur yang dimulai aplikasi desktop tidak memiliki konsol sama sekali.

### Fitur tambahan versi Windows

| Fitur | Jalur klik | Kegunaan |
|---|---|---|
| GitHub | Pengaturan → **GitHub** | **Alat:** menampilkan apakah gh dan Git for Windows terinstal beserta versinya, dan menawarkan **Instal dengan winget…** setelah menampilkan perintah dan meminta konfirmasi.<br/>**Akun:** **Masuk dengan GitHub** menjalankan `gh auth login --web --git-protocol https`. Kode sekali pakai ditampilkan dengan **Salin kode**, dan github.com/login/device terbuka. Saat masuk, tersedia **Siapkan kredensial Git** (`gh auth setup-git`) dan **Keluar…**.<br/>**MCP:** sakelar **Tambahkan server MCP GitHub** menambahkan `https://api.githubcopilot.com/mcp/`. Header-nya `Bearer ${gh:token}`, sehingga Freehand DG meminta token ke gh setiap kali dan tidak pernah menyimpannya. |
| Penginstal MCP | Pengaturan → **Server MCP** → **Tambahkan dari registri / repositori** | Mencari Registri MCP resmi, atau menerima URL repositori GitHub. Mendukung npm (`npx`), PyPI (`uvx`), citra Docker, dan server jarak jauh (streamable HTTP, SSE). Tidak ada yang berjalan sebelum konfirmasi. |
| Penginstal skill | Pengaturan → **Skill** → **Instal…** | Membaca repositori GitHub, folder `tree/<branch>/<path>`, atau `.zip`. Mencantumkan skill yang ditemukan, memeriksa front matter-nya, dan menginstal setiap skill secara utuh ke folder skill setelah Anda memilih **Instal**. |
| Impor… | Pengaturan → **Skill** → **Impor…** | Untuk satu `SKILL.md`. Sejak win.3, `.zip` yang dipilih di sini membuka pratinjau Instal…. Berkas nonteks lainnya ditolak dengan pesan. Nama berasal dari front matter atau slug nama berkas. |
| Minimalkan ke baki saat ditutup | Pengaturan → **Umum** | **Aktif secara default.** Menutup jendela menyembunyikannya ke ikon baki. Klik ikon untuk mengembalikannya. Menu ikon memiliki **Tampilkan Freehand DG**, **Periksa Pembaruan…**, dan **Keluar sepenuhnya dari Freehand**. Pertama kali, pemberitahuan menyatakan Freehand DG masih berjalan di baki. Keluar penuh secara eksplisit menghentikan layanan yang tidak sibuk setelah menyimpan draf; pekerjaan aktif atau terminal terintegrasi menghalanginya. |
| Tentang | **Bantuan → Tentang Freehand DG** | Jendela tersendiri dengan versi build, versi dan commit upstream, pemberitahuan tidak resmi, hak cipta, serta tautan ke repositori, lisensi, dan pemberitahuan pihak ketiga. Mengikuti tema dan bahasa, dan ditutup dengan `Esc` atau tombol tutup bilah judul. |
| Pembaruan | Otomatis; **Bantuan → Periksa Pembaruan…**; Pengaturan → **Umum** → **Pembaruan** | Memeriksa secara senyap 15 detik setelah mulai lalu setiap jam selama aplikasi terbuka (dan saat komputer bangun dari tidur), mengunduh di latar belakang, dan menampilkan **Pembaruan siap → Mulai ulang untuk memperbarui** di bilah samping; pembaruan juga dapat diinstal saat keluar. **Periksa Pembaruan…** membuka jendela pembaruan (memeriksa, mutakhir, versi baru dan catatannya, progres, mulai ulang, atau kesalahan). Dua sakelar, keduanya aktif secara default: pemeriksaan otomatis dan unduhan otomatis. |
| Opsi peluncuran | Pengaturan → **Umum** → **Peluncuran** | Dua sakelar, keduanya **nonaktif secara default**: **Mulai Freehand DG dalam jendela maksimal** dan **Mulai Freehand DG dalam layar penuh**. Berlaku saat peluncuran berikutnya; jendela masih terbuka tersembunyi dengan warna tema dan tampil sudah dimaksimalkan atau layar penuh setelah halamannya dirender. Keduanya tidak dapat berlaku sekaligus: mengaktifkan satu menonaktifkan lainnya (layar penuh diutamakan jika berkas pengaturan memiliki keduanya). `F11` meninggalkan layar penuh. Posisi biasa terakhir diingat, sehingga membatalkan maksimalisasi atau meninggalkan layar penuh mengembalikan posisi, dan posisi pada layar yang tidak lagi terhubung dibuang. |
| Apa yang baru | Terbuka sendiri saat peluncuran pertama setelah pembaruan; **Bantuan → Apa yang baru**; Pengaturan → **Tentang** → **Apa yang baru** | Jendela seperti Tentang dan pembaruan (bertema, kanan-ke-kiri dalam Ibrani, tanpa kilatan, ditutup dengan `Esc` atau bilah judul). Mencantumkan setiap rilis di kiri, terbaru pertama dan dipilih, serta untuk rilis pilihan Anda menunjukkan dua bagian: **perubahan FreeHand asli** (ditampilkan pada rilis pertama berdasarkan tiap versi upstream) dan **perubahan versi Windows ini** (ditambahkan, diubah, diperbaiki). Tampak dan berfungsi sama, baik terbuka sendiri setelah pembaruan maupun dari menu. Kotak centang footer **Tampilkan lagi saat peluncuran berikutnya** nonaktif setiap kali jendela terbuka; menutup jendela dengan cara apa pun menandai catatan telah dilihat, dan hanya jika kotak dicentang catatan muncul lagi saat peluncuran berikutnya. Instalasi baru tidak menampilkan apa pun. |
| Panduan Freehand DG | **Bantuan → Panduan Freehand DG** (`F1`), atau Pengaturan → **Panduan Freehand DG** → **Buka panduan** | Membuka panduan ini dalam jendela tersendiri. Berfungsi offline: penampil Markdown dan diagram Mermaid disertakan dengan aplikasi, tidak ada yang dimuat dari internet. Daftar isi di kiri dan tautan `#` melompat dalam halaman, tautan web terbuka di browser default, dan warna mengikuti tema aplikasi (jendela terbuka dalam tema, tanpa kilatan putih). |
| Ibrani | Pengaturan → **Tampilan** → **Bahasa** → **עברית** | Menerjemahkan teks antarmuka (bilah samping, pengaturan, panel, tombol, tooltip). Nama seperti Freehand DG, MCP, GitHub, Git, gh, `SKILL.md`, dan `AGENTS.md` tetap dalam Inggris. Menu desktop (Berkas, Edit, Tampilan, Jendela, Bantuan), menu baki, dialog pembaruan dan pemulihan, serta jendela **Tentang Freehand DG** juga mengikuti bahasa, dan menu langsung berubah saat beralih. Sejak 0.1.5-win.2, seluruh halaman ditata kanan-ke-kiri, bilah samping di kanan, dan langsung berubah saat beralih. Kode, path, terminal, dan diagram tetap kiri-ke-kanan, dan setiap pesan obrolan mengikuti teksnya sendiri, sehingga balasan Inggris dibaca kiri-ke-kanan. Panduan terbuka dalam Ibrani (`FREEHAND-MANUAL.he.md`), kanan-ke-kiri; beralih ke Inggris jika berkas tidak tersedia. Dalam daftar model dan chip model di samping tombol kirim, ikon merek model mempertahankan spasi sebelum namanya, baik Ibrani maupun Inggris. |
| Tema | Pengaturan → **Tampilan** → **Tema** | Selain Sistem, Terang, dan Gelap: **CAB Parchment**, tema kertas hangat, dan **Omarchy (Tokyo Night)**, tema biru gelap, keduanya dengan warna aplikasi ADADP CAB. Mewarnai halaman, Pengaturan, daftar tarik turun, panduan beserta diagramnya, dan Tentang. |

```mermaid
flowchart TD
    S["Pengaturan → Server MCP →<br/>Tambahkan dari registri / repositori"] --> Q["Cari di Registri MCP,<br/>atau tempel URL repositori GitHub"]
    Q --> C["Pilih server"]
    C --> W["Pilih cara menjalankan:<br/>npx, uvx, docker, atau remote"]
    W --> F["Isi pengaturan; rahasia masuk<br/>ke kolom kata sandi"]
    F --> P{"Runtime terinstal?<br/>Node.js, uv, Docker"}
    P -- "tidak" --> WI["Instal dengan winget…<br/>(setelah konfirmasi)"]
    WI --> RV
    P -- "ya" --> RV["Tinjau dan tambahkan…: perintah tepat,<br/>sumber, lokasi rahasia"]
    RV -- "batal" --> S
    RV -- "Tambahkan dan uji" --> ST["Rahasia disimpan di Windows<br/>Credential Manager sebagai Freehand/NAME"]
    ST --> CF["Server ditulis ke config.json;<br/>hanya menyebut nama rahasia"]
    CF --> TT["Uji: daftar alat server"]
```

### Penyegaran cache Anthropic opsional

Windows membiarkan penyegaran cache berbayar nonaktif secara default. Dalam sesi Anthropic biasa, menyegarkan prompt yang di-cache selama perintah panjang dapat menimbulkan biaya penyedia meskipun tidak ada balasan. Total sesi mencakup biaya tersebut dan mencatatnya secara terpisah. Delivery Guard selalu menonaktifkan penyegaran ini.

Untuk mengaktifkannya, tambahkan kolom `"cache_keepalive_s": 240` ke objek JSON yang ada di `config.json`. Pilih interval lebih besar dari nol dan di bawah 300 detik. Tetapkan `0` atau `null` untuk menonaktifkannya. Sesi tersimpan dapat mempertahankan interval yang dikonfigurasi eksplisit.

Contoh konfigurasi dengan penyegaran cache nonaktif:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Mulai di sini.** Pilih **Coba Delivery Guard** untuk simulasi terpandu berlabel jelas mengenai perubahan kode dan perubahan ekspektasi tes. Contoh ini tidak membuat panggilan model, berkas, atau keputusan pengiriman. Untuk peninjauan nyata, pilih **Tinjau perubahan saya** dan pilih diff teks yang tersedia di Git. Periksa persyaratan, teks yang dikirim, dan rute sebelum sengaja mengirimnya. Lakukan staging pada perubahan yang dimaksud sebelum meninjau diff staged.

Setelah Peninjauan selesai, pilih **Lihat bukti** dan buat segel untuk tanda terima peninjauan itu secara tepat. Kesalahan formulir mempertahankan peninjauan terpilih dan isian. Persetujuan terkait peninjauan, persetujuan manual tanpa peninjauan, dan keputusan historis memiliki label berbeda; pemeriksaan yang berhasil bukan penerimaan. Jika bukti terkait berubah, lakukan peninjauan baru dan segel tanda terima barunya. Waktu pemeriksaan terakhir menunjukkan pengamatan, bukan pemantauan terus-menerus. Periksa kondisi saat ini sebelum memutuskan. Pengakuan menerima temuan khusus tanpa menyelesaikannya atau menyetujui pengiriman. Saran Commit opsional melaporkan bukti terakhir dan cakupan yang belum terverifikasi tanpa memindai ulang dalam konfirmasi atau memblokir Git.

[Tonton demo tinjauan](https://freehand.adadp.com/#demo) (35 detik) · [Tonton contoh penagihan](https://freehand.adadp.com/#evidence) (42 detik)

Dalam contoh penagihan, tinjauan mencakup `return subtotal + tax`. Seseorang menghapus `+ tax` sebelum Anda menyegel bukti. Delivery Guard mendeteksi perubahan dan menonaktifkan **Catat persetujuan**. Tinjau diff terbaru dan segel tanda terima baru sebelum memutuskan. Balasan model ditulis dalam skrip. Pemeriksaan bukti lokal berjalan dalam proyek Git pengujian.

**Rute dan tanda terima.** Indikator di samping Kirim menampilkan Obrolan biasa, Review yang dilindungi, atau Probe, Work, atau Verify lokal.
Pratinjau teks keluar mengidentifikasi koneksi terpilih, batas waktu, dan batas percobaan; header bukan bagian dari
isi Review. Host memeriksa kembali saat Anda mengirim. Perintah yang diblokir atau tidak valid membiarkan draf utuh. Tanda terima
membedakan percobaan yang diizinkan, dicadangkan, dan dikirim, pembersihan lokal, penggunaan yang diamati, serta penerimaan HOLD.
Penggunaan yang hilang adalah Tidak diketahui. Tinjau diff terpilih di Git membuka pratinjau tinjauan eksplisit; tambahkan persyaratan dan periksa
teks dan sisi terpilih sebelum mengirim. Jika diff berubah, segarkan dan pilih lagi. Salin mempertahankan
draf yang terisi. Panel Perubahan sejak checkpoint terakhir membandingkan dengan checkpoint percakapan, bukan status Git;
edit manual disertakan. Gunakan Lihat perubahan Git untuk melihat perubahan repositori. Nama tampilan Freehand DG tidak
mengubah identitas produk terinstal atau profil yang ada.

Pilih perisai **Delivery Guard** di samping **Lampirkan**. Panel mencantumkan **Probe**, **Review**, **Work**, dan **Verify**. Perisai terbuka pada Probe, pemeriksaan kemampuan lokal. Memilih `/adadp-delivery-guard` dari menu garis miring membuka panel yang sama tanpa mengirim. Perluas **Parameter dan batas** untuk kedua bentuk Probe. **Sisipkan contoh** mengisi penulis pesan kosong yang memenuhi syarat tanpa mengirim apa pun; edit contoh, lalu pilih **Kirim** secara eksplisit. Jika penulis pesan berisi teks (bahkan spasi), lampiran, atau sedang sibuk, gunakan **Salin**. Membuka atau menutup panel tidak mengaktifkan Guard atau mengubah draf.

Gunakan Delivery Guard untuk memeriksa rencana, menemukan persyaratan yang hilang, atau mencoba dan memverifikasi perubahan teks kecil tanpa menyentuh berkas Anda. Disertakan dan nonaktif secara default. Hanya perintah yang Anda kirim langsung dari kotak obrolan yang memulainya. Obrolan biasa tidak berubah; setiap perintah berlaku untuk satu giliran.

**Mulai dengan Probe.** Tempel salah satunya pada baris sendiri. Memeriksa kemampuan lokal tanpa memanggil model. Bentuk kedua berfungsi meskipun saran garis miring tidak tersedia.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Tinjau teks.** Mulai perintah pada karakter paling awal, gunakan spasi di antara opsi, dan letakkan permintaan pada baris berikutnya. Host mengirim teks tinjauan Anda bersama instruksi tetap. Tidak menyertakan obrolan sebelumnya, instruksi proyek, dan lampiran. Gunakan koneksi model Freehand DG biasa Anda. Melakukan paling banyak satu percobaan model, tanpa alat, agen anak, fallback, atau percobaan ulang otomatis. Sertakan persyaratan atau checkpoint yang relevan dalam teks.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work dan Verify inline.** Pada percakapan baru, kirim Work terlebih dahulu, lalu Verify sebagai pesan terpisah dalam percakapan yang sama. Work mengganti satu kecocokan literal pada teks yang Anda berikan dan menyimpan kandidat privat dalam percakapan lokal. Verify memeriksa kandidat tersimpan yang tepat terhadap teks harapan Anda. Contoh Verify sudah memuat digest untuk contoh ini; untuk teks Anda sendiri, salin digest kandidat dari tanda terima Work. Kedua perintah tidak memanggil model atau membuka berkas proyek. Jangan tempel rahasia dalam contoh ini.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Opsi | Artinya |
|---|---|
| `mode` | `review` untuk tinjauan teks, `work` untuk satu penggantian literal, `verify` untuk memeriksa hasil tersimpan. |
| `wall` | Batas waktu untuk giliran ini: bilangan bulat positif diikuti `s` (detik) atau `m` (menit). |
| `calls`, `tools`, `agents` | Sertakan semuanya. Gunakan `1/0/0` untuk Review, `0/1/0` untuk Work atau Verify. Satu operasi inline adalah tindakan teks lokal, bukan izin menjalankan alat. |
| `order`, `batch` | Hanya diperlukan untuk Work dan Verify. Mulai setiap nama dengan huruf atau digit ASCII; gunakan hanya huruf, digit, garis bawah, atau tanda hubung (hingga 64 karakter). Gunakan kembali order, batch, dan alokasi saat memverifikasi kandidat tersebut. |
| `allocation` | Diperlukan untuk Work/Verify dan tetap untuk satu order. Tiga bilangan bulat positif: milidetik waktu operasi kumulatif, total operasi host, dan jumlah batch Work maksimum. `30000:10:5` berarti 30 detik, 10 operasi, dan 5 batch. Work dan Verify baru masing-masing membutuhkan satu operasi. Menggunakan kembali pemeriksaan tersimpan yang persis sama tidak membutuhkan operasi. |
| `require`, `tokens` | `require` opsional pada Review mencantumkan kontrol yang dipisahkan koma dan harus ditegakkan host (misalnya `timer,calls,tools,agents`). Jangan sertakan `tokens`: batas token ketat tidak didukung. Kontrol wajib yang tidak tersedia mengembalikan HOLD. |

**Kemacetan dan anggaran.** Aturan ini berlaku untuk satu order dalam satu percakapan, bukan seluruh proyek. Setelah dua perbaikan berbeda gagal pemeriksaan, atau dua batch masih belum diperiksa, Work baru ditahan. Anda masih dapat memverifikasi kandidat yang ada jika anggaran mengizinkan. Dimensi anggaran yang paling banyak digunakan memicu satu peringatan pada **70%** dan memblokir Work baru pada **85%**. Pada tenggat waktu kumulatif (**100%**), tindakan aktif tidak dapat berhasil. Jatah operasi penuh memblokir operasi baru berbiaya; jatah batch penuh memblokir batch baru, bukan Verify yang memenuhi syarat. Pemeriksaan tersimpan yang persis sama dapat digunakan kembali. Work/Verify proyek secara umum dan anggaran seluruh proyek tidak didukung.

**Baca tanda terima.** `FINISHED` berarti host menyelesaikan langkah; Verify dapat melaporkan ketidakcocokan, dan kecocokan persis pun bukan persetujuan rilis. `HOLD` berarti prasyarat hilang atau host menolak langkah. Periksa baris pertama, hapus lampiran, dan gunakan order, batch, dan digest yang sama untuk Verify. Jika skill pribadi memiliki nama yang sama, kedua salinan tidak berjalan; selesaikan konflik nama sebelum mencoba lagi. `TIMEOUT` atau `CANCELLED`: tunggu pembersihan lokal sebelum mengirim lagi; host tidak dapat mengonfirmasi kapan penyedia berhenti. `BUDGET_STOP`: periksa hasil yang sudah disimpan jika diizinkan alih-alih mencoba kembali batch yang diblokir. `INCOMPLETE` atau `ERROR`: tinjau tanda terima; reservasi tersimpan yang terputus tidak direset saat membuka kembali. Jangan mencoba kembali pekerjaan yang tidak berubah atau memulai order baru hanya untuk mereset batas.

**Bukti pengiriman yang dapat diverifikasi (opsional, sejak 0.1.6-win.4).** Perintah lokal ini mencatat apa yang diminta, apa yang ditinjau, dan siapa yang memutuskan. Tidak pernah memanggil model atau jaringan, dan tidak ada yang dicatat kecuali Anda mengirim perintah. Masing-masing menulis tanda terima host yang bagian **Bukti** menampilkan sidik jarinya; penerimaan tetap HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` mencatat sidik jari SHA-256 persyaratan, cakupan yang dinyatakan, pengecualian, dan keadaan proyek (Git HEAD, perubahan, dan berkas terpilih). Tambahkan `"review":"<run>"` untuk mengikat tanda terima Review yang telah selesai. Host menyelesaikan pengamatan awal ruang kerja yang dibatasi sebelum pengiriman ke model, dan mencatat pengamatan akhir secara terpisah. Tenggat model tidak diperpanjang. Penyegelan memerlukan pengamatan awal, akhir, dan saat penyegelan yang konsisten dan lengkap; perubahan selama tinjauan atau sebelum penyegelan menyebabkan penyimpangan, sedangkan pengamatan yang tidak tersedia, tidak konsisten, atau belum selesai menyebabkan bukti tidak lengkap. Persetujuan bukti terikat yang belum selesai, kedaluwarsa, menyimpang, atau tidak lengkap ditolak. Masukan yang dikirim ke model, keadaan ruang kerja yang diamati, dan cakupan tersegel merupakan hal terpisah; berkas dalam segel bukan bukti bahwa model meninjau berkas tersebut. Segel mandiri adalah `CAPTURED`, bukan tinjauan model.
- `evidence=status` membandingkan segel terakhir (atau `{"seal":"<run>"}`) dengan proyek saat ini dan menandai bukti **kedaluwarsa** jika commit, perubahan working tree, atau berkas yang ditinjau berubah. Tambahkan `{"requirement":"..."}` untuk memeriksa apakah persyaratan masih yang disegel.
- `evidence=approve` dengan `{"decision":"approved"}` atau `{"decision":"rejected"}` mencatat keputusan operator lokal secara terpisah dari hasil host. Tanda terima mengikat waktu UTC, asal tindakan lokal, segel yang tepat, tinjauan terikat (jika ada), sidik jari bukti, dan catatan advisori terkini. Identitas tidak diautentikasi secara independen; catatan lama mempertahankan atribusi aslinya. Tinjauan terikat yang kedaluwarsa, menyimpang, tidak lengkap, atau belum selesai, serta pemeriksaan advisori terakhir yang tidak lengkap, tidak dapat disetujui. Pemeriksaan advisori yang belum pernah dijalankan bersifat opsional. Keputusan tidak mengizinkan penggabungan GitHub.
- Gunakan `evidence=acknowledge` dengan `seal`, tanda terima `check`, dan ID `finding` yang tepat dari `evidence=status`, dengan opsi menambahkan `note`. Pengakuan menerima temuan tercatat tertentu, bukan penyelesaiannya atau persetujuan pengiriman. Pemeriksaan atau segel baru tidak mewarisinya. Pengakuan bersifat opsional; pemeriksaan yang tidak lengkap tetap memblokir persetujuan.
- `evidence=checkwash` menjalankan pemeriksaan integritas pengujian lokal eksperimental yang sudah ada, bukan mesin CheckWash native. `evidence=checkwashrun` memanggil CheckWash 0.13.2 bawaan secara eksplisit; berikan `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` atau pilih Jalankan CheckWash di laci bukti. Perintah memerlukan segel Git yang bersih dan mutakhir, byte mentah persis yang telah di-commit, rentang leluhur yang tidak kosong, serta penyimpanan objek Git for Windows normal yang didukung. Kedua ID commit harus lengkap dan menggunakan huruf kecil. Salinan lokal sekali pakai mengecualikan konten yang diabaikan dan tidak terlacak, menggunakan lingkungan yang disanitasi dan path Git tetap, serta tidak pernah mengunggah temuan. Berlaku tenggat bersama 30 detik, batas 6.000 objek/path, batas objek/pack 32 MiB, batas keluaran 256 KiB, dan batas 200 temuan. Penyimpanan shallow/alternate/promisor, worktree tertaut, reparse point, submodul, filter atau encoding yang belum terverifikasi, masukan yang tidak terbaca, serta rentang yang tidak didukung atau kosong ditolak atau secara eksplisit dinyatakan tidak lengkap/tidak berlaku. Hasil yang diterima tetapi tidak lengkap memblokir persetujuan hingga pelaksanaan ulang yang lengkap. Hasil lulus native dapat memuat temuan advisori; tidak adanya temuan bukan bukti kebenaran atau bahwa target telah diperiksa.
- `evidence=offscript` mengimpor catatan yang disediakan operator dan terikat pada segel yang tepat. Format lama `commit` dan `result` (`PASS` atau `FAIL`) tetap didukung. `record` yang lebih lengkap memuat `base`, `head`, `exit_code`, `contract_sha256` dan `adapter` opsional (schema_version, gate, version, verdict, dan findings). Digest catatan dan adaptor yang sebenarnya dibedakan dari hash eksternal yang diklaim. Adaptor sumber yang tidak bergantung pada tugas `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` menghasilkan protokol OffScript v1 (allow/0, flag/1, error/2); kontrak tugas tidak didukung. Hasil gate bukan persetujuan; asal-usul yang diimpor diberikan oleh operator, tidak diverifikasi secara independen. Tidak ada korpus buta atau penilaian yang disertakan.
- Laci bukti menyediakan tindakan lokal yang sama, termasuk CheckWash native dan pengakuan. Membuka laci, obrolan biasa, pemutaran ulang, atau mengimpor bukti tidak pernah menjalankan mesin. Pemeriksaan yang sedang berjalan dapat dibatalkan tanpa mengganggu pekerjaan percakapan lain yang tidak terkait.
- `evidence=export` menulis **laporan lokal siap PR** (Markdown) yang terikat pada commit tersegel ke folder percakapan, di bawah `delivery-guard-evidence/`. Tambahkan `{"preview": true}` untuk melihat laporan tanpa menulisnya. Penyimpanan memerlukan `"expected_digest"`, SHA-256 laporan pratinjau; jika bukti berubah sejak pratinjau, penyimpanan ditolak, tidak ada yang ditulis, dan Anda mempratinjau laporan yang berubah lagi, sehingga berkas tersimpan persis seperti yang Anda pratinjau. Tambahkan `{"pull_request":12}` untuk memberi label bagi pull request; tanpanya, berkas adalah alternatif lokal yang dipatok pada commit. Token, rahasia, dan path absolut lokal dihapus, tetapi penyuntingan dilakukan semaksimal mungkin: pratinjau dan periksa laporan sebelum berbagi. Tidak ada yang diunggah atau ditulis ke GitHub.

**Laci bukti pengiriman.** Buka dengan tombol **Bukti** di header percakapan atau dengan **Lihat bukti** pada tanda terima Delivery Guard. Berada di samping percakapan yang tetap terlihat, dalam kedua puluh bahasa dan keempat tema. Menampilkan apakah bukti mutakhir, kedaluwarsa, atau tidak lengkap, hasil host (Ditangkap, atau hasil tinjauan terikat) terpisah dari keputusan Anda (Tertunda, Disetujui, atau Ditolak), dan masukan tersegel, dengan sidik jari dan cakupan di bawah **Sidik jari & detail cakupan**. Di bawah **Pemeriksaan advisori** (bertanda **Bukan persetujuan**) Anda dapat menjalankan pemeriksaan integritas pengujian dan melampirkan catatan OffScript. Tombol **Periksa keadaan saat ini**, **Segel baru...**, **Catat persetujuan...**, **Tolak...**, dan **Ekspor...** menjalankan tindakan lokal yang sama dengan perintah yang diketik; **Ekspor...** menampilkan pratinjau laporan lokal siap PR sebelum Anda menyimpan atau menyalin. Persetujuan dan penolakan hanya terjadi ketika Anda mengonfirmasinya. **Lihat bukti** pada tanda terima membuka segel tanda terima itu sendiri; pada tanda terima tinjauan membuka segel terakhir yang terikat pada tinjauan tersebut. Permintaan dan konfirmasi laci terikat pada percakapan dan segel atau tinjauan terpilih, sehingga beralih percakapan, segel, atau tinjauan tidak pernah menampilkan atau mengubah bukti percakapan atau pilihan lain. Pada tanda terima tinjauan yang belum memiliki segel, **Lihat bukti** menampilkan **Tidak ada segel untuk tinjauan ini** dan memilih tinjauan itu terlebih dahulu pada formulir segel, bukan menampilkan segel selanjutnya yang tidak terkait. Sebelum segel pertama, laci mencantumkan tanda terima tinjauan yang dapat diikat segel pertama.

Bukti tetap berada dalam percakapan tempat bukti disegel. Sidik jari membuktikan bahwa konten tidak berubah; bukan persetujuan.

### Versi dan riwayat rilis

Rilis dinamai `<upstream version>-win.<n>` dan diberi tag `v<version>`. Misalnya, `0.1.3-win.3` adalah versi Windows ketiga FreeHand v0.1.3.

| Versi | Tanggal | Perubahan utama |
|---|---|---|
| 0.1.3-win.1 | 9 Des 2026 | Versi Windows native pertama FreeHand v0.1.3, diperbarui dari repositori ini |
| 0.1.3-win.2 | 9 Des 2026 | Baki saat ditutup, Tentang Freehand DG, Pengaturan → GitHub, penginstal MCP, penginstal skill. Perbaikan: jendela cmd saat mulai, grup model duplikat, daftar tarik turun tidak terbaca, penghapusan skill |
| 0.1.3-win.3 | 9 Des 2026 | Impor… mengirim `.zip` ke penginstal skill dan menolak berkas biner. CI mengoperasikan halaman Skill |
| 0.1.3-win.4 | 9 Des 2026 | **Bantuan → Panduan Freehand DG** (`F1`) dan Pengaturan → **Panduan Freehand DG**: panduan ini dalam penampil offline dengan diagram. Ibrani (עברית) di Pengaturan → Tampilan → Bahasa |
| 0.1.4-win.1 | 9 Des 2026 | Berdasarkan FreeHand v0.1.4: perbaikan keamanan token dalam cookie, pratinjau matematika dan gambar, Undo yang mempertahankan edit Anda. Patch Windows di-porting ke worker MCP CLI bawaan; `freehand acp` belum tersedia |
| 0.1.4-win.2 | 9 Des 2026 | `freehand acp` (sesi ACP) berfungsi di Windows. Ibrani kini mencakup menu desktop, baki, dialog, dan jendela Tentang, 138 string antarmuka tambahan, serta panduan Ibrani (kanan-ke-kiri di penampil) |
| 0.1.4-win.3 | 9 Des 2026 | ACP: perbaikan batas waktu penulisan yang memblokir pada Windows dan pengujian proses/path/penguncian; kedua suite ACP upstream wajib di CI Windows. |
| 0.1.5-win.1 | 10 Des 2026 | Berdasarkan FreeHand v0.1.5: pemadatan fallback, keamanan urutan escape dan penyalinan tetikus yang lebih baik di terminal, `~/.freehand` privat, perbaikan MCP dan Undo. Patch Windows di-porting; pemeriksaan home privat tidak lagi merusak Windows; Ibrani untuk catatan pemadatan baru |
| 0.1.5-win.2 | 11 Des 2026 | Rilis antarmuka: Panduan terbuka gelap tanpa kilatan putih, Ibrani untuk setiap string, halaman kanan-ke-kiri dalam Ibrani, tema CAB Parchment dan Omarchy (Tokyo Night), serta jendela Tentang yang dirancang |
| 0.1.5-win.3 | 11 Des 2026 | Pembaruan otomatis senyap (periksa, unduh latar belakang, Mulai ulang untuk memperbarui, instal saat keluar) dengan dua sakelar dalam Pengaturan, dan jendela pembaruan alih-alih kotak pesan. Pemilih model Ibrani mempertahankan spasi setelah ikon; Tentang lebih lebar tanpa tombol Tutup |
| 0.1.5-win.4 | 11 Des 2026 | **Pengaturan → Umum → Peluncuran** (mulai dalam jendela maksimal, mulai layar penuh) dan posisi jendela dipertahankan lebih baik; jendela **Apa yang baru** setelah pembaruan dan dari **Bantuan → Apa yang baru**, dengan perubahan FreeHand asli dan versi ini untuk setiap rilis sejak versi Anda; panduan ini dimutakhirkan |
| 0.1.5-win.5 | 12 Des 2026 | Aplikasi kini memeriksa pembaruan setiap jam saat terbuka (sebelumnya empat jam), dan setelah tidur. Di balik layar: pembuatan, pemeriksaan, dan publikasi pembaruan (persiapan sumber berbasis overlay, pemeriksaan identitas sumber, alat build dipatok, publikasi draf terlebih dahulu). Tidak ada perubahan cara aplikasi bekerja |
| 0.1.5-win.6 | 12 Des 2026 | Penguatan keamanan: server MCP jarak jauh tidak dapat menerima kredensial Anda di alamat lain atau melalui HTTP biasa, penambahan server MCP menginstal persis yang dikonfirmasi, impor skill lebih ketat, rahasia Windows hanya di Credential Manager, pemeriksaan metadata pembaruan lebih ketat, dan catatan lebih jelas bahwa penginstal tidak ditandatangani. Tidak ada fitur baru |
| 0.1.5-win.7 | 15 Des 2026 | Repositori pindah ke **adadp/freehand-windows** (tautan, Tentang, dan alamat pembaruan kini mengarah ke sana; salinan terinstal terus diperbarui). Jendela **Apa yang baru** setelah pembaruan kini sama dengan jendela lengkap **Bantuan → Apa yang baru**, dengan setiap rilis di kiri. Setiap bilah gulir di aplikasi dan jendelanya kini tipis dan halus seperti navigasi Pengaturan. Tidak ada perubahan lain |
| 0.1.5-win.8 | 15 Des 2026 | Bilah gulir tipis tanpa panah di seluruh aplikasi. Dalam **Apa yang baru**, bilah gulir detail berada di tepi jendela dan daftar rilis memiliki lebih banyak ruang di samping bilah gulirnya. Tema kontras Windows mempertahankan bilah gulir native. |
| 0.1.6-win.1 | 20 Des 2026 | Berdasarkan FreeHand v0.1.6. Menambahkan Delivery Guard 0.3.0, menu konteks Windows, dan penyegaran cache Anthropic opsional. Memperbaiki tindakan folder Windows dan penemuan percakapan bernama atau disematkan. |
| 0.1.6-win.2 | 22 Des 2026 | Branding Freehand DG, ikon Ribbon, pratinjau Delivery Guard dan tinjauan diff Git terpilih, pemilihan berkas dan Changes checkpoint yang ditingkatkan, percakapan draf bernama, serta penyiapan Git for Windows opsional. |
| 0.1.6-win.3 | 24 Des 2026 | Karya Ribbon Freehand DG pada halaman sambutan, selesai, dan header Setup serta program Setup dan uninstaller. Delivery Guard Review menerima login ChatGPT tersimpan yang dapat disegarkan dalam pratinjau offline-nya dan memperbarui token akses kedaluwarsa saat Kirim eksplisit. Tinjauan mempertahankan koneksi dan akun pratinjau; keluar atau mengubah koneksi sebelum Kirim menghentikannya alih-alih menggunakan kredensial lain. Identitas instalasi, folder, pintasan, dan nama berkas Setup tidak berubah. |
| 0.1.6-win.4 | 24 Des 2026 | Halaman sambutan menampilkan tagline dua baris "Beri agen AI Anda kebebasan." / "Tetap pegang keputusan akhir.", dengan tulisan Ibrani yang sesuai dalam Ibrani. Berkas Setup bernama `Freehand-DG-Windows-<version>-x64-Setup.exe`; updater tetap menerima nama sebelumnya. Delivery Guard menambahkan perintah bukti lokal opsional: sidik jari tanda terima SHA-256, hasil host dan persetujuan manusia terpisah, penandaan bukti kedaluwarsa, laporan lokal siap PR dengan pratinjau, pemeriksaan integritas pengujian lokal (eksperimental), dan catatan OffScript opsional dari operator. Segel dapat mengikat ke tanda terima tinjauan Delivery Guard; jika tidak, ini penangkapan keadaan (`CAPTURED`). Bukti tidak lengkap gagal secara tertutup. Laci Bukti pengiriman yang dapat diciutkan menampilkan bukti di samping percakapan. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 Des 2026 | Berdasarkan Microsoft FreeHand v0.2.0 Preview dengan ConPTY native. DG menggunakan profil `.freehand-dg` terpisah. Percakapan lama tetap di tempat tanpa impor otomatis. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 Des 2026 | Antarmuka, panduan, dan Apa yang baru tersedia dalam sembilan bahasa. Instalasi baru menggunakan folder DG terpisah secara default. Setup memeriksa proses DG yang berjalan. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 30 Des 2026 | Keamanan Undo, 13 bahasa, penginstal ditandatangani secara digital, dan catatan penerimaan independen. |
| 0.2.2-win.1 | 30 Des 2026 | Migrasi Microsoft v0.2.2, dukungan 18 bahasa, dan penyimpanan checkpoint terbatas; perlindungan DG dipertahankan. |
| 0.2.2-win.2 | 2026-12-31 | Pengikatan tinjauan Delivery Guard dan atribusi keputusan lokal, pengakuan temuan, bukti CheckWash dan OffScript opsional, perbaikan catatan updater. |
| 0.2.2-win.3 | 2026-12-31 | Tanda terima Delivery Guard yang lebih jelas memisahkan hasil, asal-usul keputusan lokal yang tepat, dan kelayakan persetujuan saat ini. Detail teknis tetap tersedia, dan pembacaan status pasif tetap diaudit tanpa memenuhi percakapan. |
| 0.2.2-win.4 | 2027-01-01 | Menambahkan bahasa Arab dan Hindi sehingga antarmuka desktop, panduan, riwayat rilis, aksesibilitas, dan ilustrasi sambutan mendukung 20 bahasa. Mendesain ulang Coba Delivery Guard dengan kartu contoh yang jelas, jarak lebih baik, fokus papan ketik, dan gaya sesuai tema. Perintah native yang tidak dapat digunakan selama dialog modal dinonaktifkan dan dipulihkan saat dialog ditutup. |

### Lokasi data dan rahasia

| Lokasi | Isi |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (atau `%FREEHAND_HOME%`) | Sesi, `config.json` (pengaturan dan server MCP), `auth.json` (login model dan kunci), `skills\`, `AGENTS.md`, snapshot |
| Windows Credential Manager, `Freehand/<NAME>` | Rahasia yang disimpan penginstal MCP. `config.json` hanya memuat `${secret:NAME}` |
| Penyimpanan gh sendiri | Token GitHub. Freehand DG membacanya dengan `gh auth token` saat diperlukan |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Preferensi desktop: posisi jendela, pintasan, `minimizeToTray` |

### Batas yang diketahui

- Shell model adalah Git Bash, dengan path seperti `/c/...`.
- Server MCP persisten dimulai ulang pada setiap panggilan.
- ACP pada Windows menulis ke klien dengan penulisan yang memblokir, sehingga klien yang berhenti membaca dapat membuatnya macet; pada Linux dan macOS, kondisi itu dideteksi dan dihentikan.
- Di terminal yang mendukung gambar papan klip, Ctrl+V dapat melampirkan gambar ketika tidak ada teks yang ditempel. Terminal true-colour menggunakan warna yang didukungnya.
- Penginstal MCP menjalankan kode server, jadi tambahkan hanya server yang Anda percayai. Hanya paket stdio dan remote yang didukung, dan perintah yang diperkirakan dari repositori mungkin perlu diedit.
- Instalasi winget dapat meminta izin Windows, dan Freehand DG mungkin perlu dimulai ulang untuk melihat alat yang baru diinstal.
- Periksa catatan rilis GitHub untuk status penandatanganan versi Anda.
- Kotak pesan pemulihan native diterjemahkan tetapi ditata kiri-ke-kanan (pembaruan memiliki jendela sendiri). Tanggal ditulis dengan gaya Inggris, dan model membalas dalam bahasa apa pun yang ditulisnya.

---


**Kepercayaan distribusi:** Periksa catatan rilis GitHub untuk status penandatanganan penginstal; jangan berasumsi penginstal ditandatangani. Pemeriksaan SHA-256 dan SHA-512 memverifikasi integritas terhadap metadata rilis tepercaya, bukan identitas penerbit independen. Kredensial Windows menggunakan Credential Manager; penyimpanan teks biasa hanya untuk pengujian eksplisit. Koneksi MCP jarak jauh yang membawa kredensial memerlukan HTTPS kecuali loopback lokal.

## 3. Alur kerja yang disarankan

### 3.1 Bekerja pada repositori GitHub

1. Masuk sekali: Pengaturan → **GitHub** → **Masuk dengan GitHub**. Masukkan kode yang ditampilkan, lalu pilih **Siapkan kredensial Git**.
2. Klon repositori di terminal, misalnya `git clone https://github.com/<owner>/<repo>`.
3. Dalam aplikasi, pilih **Berkas → Buka Folder…** (`Ctrl+O`) dan pilih hasil klon. Jawab pertanyaan kepercayaan.
4. Mulai **Percakapan baru** di proyek tersebut dan jelaskan tugasnya. Lihat hasilnya di **Perubahan**.
5. Gunakan menu **Tindakan Git…** pada ringkasan ruang kerja untuk commit dan push, atau **Commit, push & PR** untuk membuka pull request dengan `gh`.

```mermaid
flowchart LR
    A["Pengaturan → GitHub:<br/>masuk, siapkan kredensial Git"] --> B["git clone"]
    B --> C["Berkas → Buka Folder…"]
    C --> D["Percakapan baru:<br/>jelaskan tugas"]
    D --> E["Tinjau Perubahan"]
    E --> F["Tindakan Git…:<br/>Commit, push & PR"]
```

### 3.2 Tambahkan server MCP dari registri

1. Buka Pengaturan → **Server MCP** dan gulir ke **Tambahkan dari registri / repositori**.
2. Ketik nama atau tempel URL repositori GitHub, lalu pilih **Cari** dan **Pilih** salah satu hasil.
3. Pilih cara menjalankannya di bawah **Jalankan dengan**, dan isi pengaturan yang dicantumkan.
4. Pilih **Tinjau dan tambahkan…**. Periksa perintah tepat dan sumbernya, lalu **Tambahkan dan uji**.
5. Dalam percakapan baru, minta model menggunakan server. Model mendaftarkan sendiri alat server.

### 3.3 Instal dan gunakan skill

1. Buka Pengaturan → **Skill** → **Instal…**.
2. Pilih **Pilih .zip…** dan pilih `.zip` skill, atau tempel URL GitHub dan pilih **Baca**.
3. Pada pratinjau, centang skill yang diinginkan dan pilih **Instal**. Jika menggunakan **Impor…** dengan `.zip`, Anda memperoleh pratinjau yang sama.
4. Dalam percakapan, ketik `/android-kotlin` untuk meminta model menggunakan skill. Atau cukup jelaskan tugas Android, dan model membaca skill saat cocok.
5. Untuk menghapusnya nanti, gunakan **Hapus…** di samping skill. Ini menghapus seluruh foldernya setelah Anda mengonfirmasi.

```mermaid
flowchart TD
    A["Pengaturan → Skill"] --> B{"Sumber"}
    B -- "zip" --> C["Instal… → Pilih .zip…"]
    B -- "URL GitHub" --> D["Instal… → tempel URL → Baca"]
    C --> E["Pratinjau: centang skill"]
    D --> E
    E --> F["Instal"]
    F --> G["Percakapan: /android-kotlin<br/>atau jelaskan tugas"]
```

### 3.4 Siklus tinjauan dan perbaikan

Freehand DG tidak meminta izin sebelum menjalankan perintah. Anda tetap memegang kendali dengan meninjau diff dan membatalkan giliran.

1. Minta perubahan, misalnya "Tambahkan pengujian untuk parser".
2. Saat giliran berakhir, buka **Perubahan** (chip pada header) untuk melihat perubahan.
3. Pada berkas, pilih **Komentar / umpan balik** dan jelaskan apa yang harus berbeda. Masuk ke draf Anda. Tambahkan lebih banyak komentar, lalu kirim.
4. Jika giliran salah, gunakan **Batalkan perubahan ini** atau **Kembalikan berkas ini…**.
5. Ulangi hingga diff tampak benar, lalu commit.

### 3.5 Tetap mutakhir

1. Tidak perlu bertindak: aplikasi memeriksa secara senyap 15 detik setelah mulai lalu setiap jam saat terbuka, dan mengunduh rilis baru di latar belakang (kedua sakelar ada di Pengaturan → **Umum** → **Pembaruan**). Untuk memeriksa sekarang, gunakan **Bantuan → Periksa Pembaruan…**.
2. Saat unduhan siap, pemberitahuan di atas footer bilah samping menampilkan **Pembaruan siap**. Pilih **Mulai ulang untuk memperbarui**, atau keluar dari Freehand DG setelah menyelesaikan pekerjaan: pembaruan diinstal jika layanan latar belakang dapat berhenti dengan aman. Simpan draf dan pekerjaan terlebih dahulu. Jika unduhan otomatis nonaktif, pemberitahuan menampilkan **Pembaruan tersedia** dan menawarkan **Unduh**.
3. Setelah pembaruan, **Apa yang baru** terbuka sekali, mencantumkan setiap rilis dengan yang terbaru dipilih. Buka lagi dari **Bantuan → Apa yang baru**.
4. Periksa versi di **Bantuan → Tentang Freehand DG**.

---

## 4. Pemecahan masalah

| Masalah | Yang dapat dicoba |
|---|---|
| SmartScreen memperingatkan tentang penginstal | Periksa status penandatanganan rilis dan SHA-256. Hentikan jika tidak cocok, atau jika organisasi Anda memblokir penginstal. |
| "Git for Windows' bash.exe was not installed" | Instal Git for Windows, atau tetapkan `FREEHAND_BASH` ke path lengkap `bash.exe`-nya |
| Alat baru yang diinstal dengan winget tidak ditemukan | Mulai ulang Freehand DG agar membaca PATH baru |
| Server MCP ditambahkan tetapi tidak menjawab | Periksa pengaturannya pada langkah tinjauan, dan bahwa Node.js, uv, atau Docker terinstal. Hapus pada Pengaturan → **Server MCP** dan tambahkan lagi |
| Server MCP GitHub tidak dapat diaktifkan | Masuk pada Pengaturan → **GitHub** terlebih dahulu. Jika server lain bernama `github`, hapus |
| Freehand DG terbuka dalam jendela maksimal atau layar penuh dan Anda tidak menginginkannya | Nonaktifkan Pengaturan → **Umum** → **Peluncuran**. `F11` meninggalkan layar penuh, dan membatalkan maksimalisasi mengembalikan ukuran jendela sebelumnya |
| Jendela Apa yang baru muncul lagi, atau Anda ingin membukanya kembali | Muncul sekali setelah pembaruan, atau lagi jika Anda mencentang **Tampilkan lagi saat peluncuran berikutnya** sebelum menutupnya. Buka kapan saja dari **Bantuan → Apa yang baru** |
| Jendela menghilang saat ditutup | Berada di baki (aktif secara default). Klik ikon baki, atau nonaktifkan Pengaturan → **Umum** → **Minimalkan ke baki saat ditutup** |
| Model mengubah berkas yang tidak Anda inginkan | Gunakan **Batalkan perubahan ini**, **Kembalikan berkas ini…**, atau rewind ke sebelum salah satu pesan Anda |

---

*Versi Windows komunitas yang dikelola oleh ADADP AI. Tidak berafiliasi dengan Microsoft.*
