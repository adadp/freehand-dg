# Changelog

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Perubahan pada versi Windows tidak resmi. Perubahan upstream sendiri ada di [changelog FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Versi menggunakan `<upstream>-win.<n>` (lihat README).

## [0.2.2-win.4] - 2027-01-01

- Menambahkan bahasa Arab dan Hindi sehingga antarmuka desktop, panduan, riwayat rilis, aksesibilitas, dan ilustrasi sambutan mendukung 20 bahasa.
- Mendesain ulang Coba Delivery Guard dengan kartu contoh yang jelas, jarak lebih baik, fokus papan ketik, dan gaya sesuai tema. Perintah native yang tidak dapat digunakan selama dialog modal dinonaktifkan dan dipulihkan saat dialog ditutup.
- Jendela Tentang menyatakan bahwa Freehand DG adalah edisi Windows independen yang dikelola ADADP AI LTD, dengan tetap mencantumkan atribusi Microsoft dan keterangan tidak berafiliasi.

## [0.2.2-win.3] - 2026-12-31

- Tanda terima Delivery Guard yang lebih jelas memisahkan hasil, asal-usul keputusan lokal yang tepat, dan kelayakan persetujuan saat ini. Detail teknis tetap tersedia, dan pembacaan status pasif tetap diaudit tanpa memenuhi percakapan.
- Mempertahankan peninjauan terpilih dan isian formulir setelah kesalahan. Bukti diperbarui saat fokus kembali dan perubahan terdeteksi, menunjukkan waktu pemeriksaan terakhir, serta menonaktifkan persetujuan saat kemutakhiran tidak diketahui. Perlindungan penolakan terkait peninjauan dan pemulihan yang ada tidak berubah.
- Git dan Bukti berbagi satu ruang panel samping yang terlihat. Tinjau perubahan saya membuka rute peninjauan diff eksplisit yang ada. Saran Commit nonblokir melaporkan fakta tercatat dan cakupan belum terverifikasi; tidak memindai ulang dalam konfirmasi, membuktikan cakupan setiap bagian perubahan, atau menegakkan kebijakan pengiriman.
- Menambah simulasi terpandu opsional berlabel jelas untuk kode yang berubah dan ekspektasi tes yang berubah, tanpa panggilan model, perubahan proyek, atau keputusan tersimpan. Seluruh delapan belas bahasa, empat tema, dan perintah bukti lokal yang ada tetap didukung.
- Urungkan dan Putar Ulang dengan pemulihan berkas kini menolak seluruh operasi saat penghapusan yang sebelumnya direkam harus dipulihkan, tetapi berkas pengganti dikecualikan oleh aturan snapshot saat ini. Berkas pengganti, berkas lain, percakapan, dan riwayat titik pemeriksaan tetap utuh; memindahkan penghalang memungkinkan pemulihan.

## [0.2.2-win.2] - 2026-12-31

- Persetujuan terikat tinjauan kini menunggu penangkapan awal ruang kerja yang dibatasi dan memerlukan pengamatan awal, akhir, dan saat penyegelan yang lengkap serta konsisten. Masukan model, ruang kerja yang diamati, dan cakupan tersegel tetap berbeda; bukti yang hilang atau berubah menyebabkan persetujuan ditolak.
- Keputusan lokal mengikat segel yang tepat, tinjauan, sidik jari bukti, waktu UTC, asal tindakan lokal, dan catatan advisori. Identitas operator tidak diautentikasi secara independen. Mengakui temuan bukan penyelesaian atau persetujuan.
- Menambahkan CheckWash 0.13.2 native opsional untuk rentang Git yang bersih, telah di-commit, dan dipilih secara eksplisit, serta adaptor/impor OffScript yang tidak bergantung pada tugas. Hasil tetap bersifat advisori dan lokal; pemeriksaan yang tidak lengkap memblokir persetujuan, dan tidak adanya temuan tidak membuktikan bahwa target diperiksa.
- Updater Windows mengaitkan catatan rilis dengan versi target sebenarnya, menampilkan seluruh bahasa yang relevan dan detail bersama sebagai teks inert yang dapat dibaca, serta membedakan dengan jelas versi terinstal dan versi terunduh. Perlindungan penandatanganan, Undo, dan koeksistensi yang ada tetap dipertahankan.

## [0.2.2-win.1] - 2026-12-30

- Didasarkan ulang pada Microsoft FreeHand 0.2.2 Preview. Mencakup hasil alat tersimpan, perbaikan penanganan koneksi dan login, peningkatan terminal, serta perbaikan keamanan upstream. Profil dan identitas DG independen serta perilaku Delivery Guard opsional dipertahankan.
- Menambahkan bahasa Tionghoa Tradisional, Indonesia, Turki, Ukraina, dan Vietnam. Antarmuka, kontrol Windows native, panduan, riwayat rilis, aksesibilitas, dan karya tulisan tangan sambutan mendukung delapan belas bahasa, dengan tetap mempertahankan bahasa Ibrani dan Belanda.
- Snapshot melewati unduhan parsial umum dan berkas individual di atas 10 MiB. Anggaran 100 MiB konten yang berubah berlaku selama satu giliran, dan ruang disk yang rendah dapat mencegah penerimaan checkpoint. Riwayat dibatasi 100 checkpoint per sesi dan kedaluwarsa setelah 30 hari tanpa batas baru yang dicatat.
- DG mempertahankan penerimaan handle terverifikasi, perlindungan path yang diabaikan dan pencegahan pengungkapan, pemeriksaan pemulihan historis, serta pemulihan konten yang sudah disiapkan. Checkpoint yang dibuang atau kedaluwarsa bukan checkpoint yang berhasil digunakan; cakupan yang tidak cukup harus menolak rewind pemulihan berkas sebelum mengubah berkas atau riwayat percakapan.
- Rewind khusus percakapan tidak menunggu pemindaian berkas. Keluar sepenuhnya secara eksplisit mempertahankan draf dan menghentikan layanan yang tidak sibuk; pekerjaan atau terminal yang berjalan mencegahnya. Baki native DG, updater, dan identitas instalasi terpisah yang ada tetap dipertahankan.
- Integritas persetujuan Delivery Guard, pengikatan tinjauan, keandalan percobaan pertama, pengakuan advisori, dan integrasi eksperimental tetap menjadi alur kerja terpisah; rilis ini tidak mengklaim bahwa semuanya telah diperbaiki.

## [0.2.1-win.1] - 2026-12-30

- Didasarkan ulang pada Microsoft FreeHand 0.2.1 Preview. Freehand DG mempertahankan direktori data Windows terpisah, menu native, feed pembaruan, sembilan bahasa, dan batas Delivery Guard yang ada.
- Menambahkan bahasa Korea, Portugis Brasil, Polandia, dan Belanda ke sembilan bahasa yang ada. Antarmuka, menu dan dialog Windows native, label aksesibilitas, panduan, riwayat rilis, serta tagline sambutan tulisan tangan kini mendukung tiga belas bahasa. Pemilih bahasa selalu menampilkan nama asli diikuti nama Inggris.
- Undo dan rewind pemulihan berkas melindungi berkas yang telah diabaikan ketika aturan pengabaian Git atau cabang berubah. Keluaran Changes default tidak mengekspos isinya. Checkpoint historis tanpa bukti memadai mempertahankan berkas ambigu atau menolak pemulihan; tidak adanya akhir giliran menyebabkan pemulihan ditolak. Cadangkan berkas Anda dan periksa perubahan yang diusulkan sebelum memulihkan.
- Pemulihan berkas ditolak sebelum mengubah berkas atau riwayat percakapan jika checkpoint atau konten tersimpan yang diperlukan tidak tersedia. Checkpoint dapat bergantung pada objek Git dalam proyek yang dapat hilang selama pembersihan repositori; checkpoint bukan cadangan.
- Penangkapan ruang kerja yang mendeteksi keadaan Git atau inventaris berkas yang tidak konsisten tetap tidak terverifikasi. Bukti tinjauan yang tidak lengkap, kedaluwarsa, atau menyimpang tetap tidak dapat disetujui. Rilis keamanan ini tidak menjanjikan peningkatan tingkat persetujuan percobaan pertama atau identitas operator yang diautentikasi secara independen.
- Waktu tunggu checkpoint Windows dibatasi sepuluh detik. Checkpoint selesai yang telah digunakan secara sah dalam pemulihan berhasil tidak lagi menghalangi Undo sehat berikutnya. Jika riwayat pemulihan tidak dapat diselesaikan, pemulihan berkas selanjutnya ditolak; berkas atau riwayat percakapan mungkin sudah berubah. Periksa ruang kerja dan riwayat sebelum Undo berikutnya; jangan ulangi pemulihan.
- Push biasanya menargetkan nama cabang saat ini pada remote terpilih, bahkan saat cabang melacak cabang bernama berbeda. Pengaturan upstream atau pelacakan eksplisit dipatuhi. Konfirmasi push dan pull request menampilkan tujuan push yang tepat, sedangkan Pull menampilkan cabang yang dilacak.

## [0.2.0-win.2] - 2026-12-28

- Menambahkan bahasa Prancis, Jerman, Italia, Jepang, Rusia, dan Spanyol di samping Inggris, Ibrani, dan Tionghoa Sederhana. Pilih bahasa Anda di Pengaturan → Tampilan. Bahasa Ibrani mempertahankan tata letak kanan-ke-kiri; bahasa lain menggunakan kiri-ke-kanan. Pemilih bahasa selalu menggunakan nama asli tiap bahasa diikuti nama Inggrisnya, terlepas dari bahasa aktif.
- Melokalkan antarmuka aplikasi, menu Windows, baki sistem, dialog, updater, dan pesan Delivery Guard dalam kesembilan bahasa, termasuk pesan dinamis dengan jumlah dan nama berkas. Perintah literal, data proyek, pengenal, dan sidik jari bukti tidak berubah; pemilihan bahasa tidak mengganti model terpilih atau mengizinkan pekerjaan apa pun.
- Tagline sambutan menggunakan karya SVG tulisan tangan atau kaligrafi yang sesuai aksara dan cocok dengan kata-kata situs web dalam kesembilan bahasa dan empat tema. Karya disertakan secara lokal dan tidak memerlukan instalasi font atau permintaan font jarak jauh.
- Menyertakan panduan lengkap yang dilokalkan serta riwayat rilis Apa yang baru dalam kesembilan bahasa. Bantuan → Panduan Freehand DG (F1) membuka panduan untuk bahasa terpilih; jika panduan tidak tersedia, aplikasi menyatakan penggunaan versi Inggris sebagai pengganti alih-alih berpura-pura telah diterjemahkan. Changelog Markdown lokal melengkapi changelog Inggris kanonis.
- Tetap berdasarkan Microsoft FreeHand v0.2.0 Preview. Git for Windows diperlukan; direktori data Freehand DG independen (%USERPROFILE%\.freehand-dg), identitas aplikasi, updater produksi, dan kebijakan Delivery Guard 0.3.0 tidak berubah. Delivery Guard opsional dan nonaktif secara default. Penginstal tetap tidak ditandatangani hingga Azure Artifact Signing tervalidasi dan beroperasi.
- Instalasi per pengguna yang baru menggunakan %LOCALAPPDATA%\Programs\freehand-dg, terpisah dari Microsoft FreeHand. Setup mempertahankan path pemutakhiran khusus yang valid, menolak tujuan terisi atau campuran dan proses DG aktif, serta dapat mengganti registrasi win.1 yang hilang dan terverifikasi tanpa menghapus kedua profil data.
- Ribbon F dengan perisai diperbesar agar sesuai tinggi F asli FreeHand pada bilah samping, sambutan, dan animasi peluncuran, dengan transisi mulus dipertahankan.
- Memperkuat atribusi ADADP AI LTD atas Delivery Guard asli, peningkatan Windows, pelokalan, dan kontribusi dokumentasi. Distribusi sumber dan terinstal mempertahankan pemberitahuan MIT Microsoft dan ADADP; kredit yang terlihat dan disarankan bersifat sukarela. Ketentuan lisensi MIT dan hak pihak ketiga tidak berubah.

## [0.2.0-win.1] - 2026-12-27

Berdasarkan [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Penting untuk pemutakhiran: Freehand DG 0.2.0-win.1 menggunakan `%USERPROFILE%\.freehand-dg`, terpisah dari `%USERPROFILE%\.freehand` Microsoft FreeHand. Pemutakhiran dari rilis DG yang lebih lama memulai profil data baru kecuali direktori home baru sudah ada. Percakapan, draf, skill, pengaturan, dan data login lama tidak dipindahkan atau dihapus. Hanya bahasa dan tema desktop tersimpan yang dibawa ke direktori home DG default yang belum ada; pengaturan home baru yang sudah ada dan profil override eksplisit tidak ditimpa. Daftar percakapan kosong tidak berarti data hilang. Simpan folder lama dan cadangan Anda. `FREEHAND_HOME` eksplisit mengesampingkan default; jangan arahkan kedua edisi ke folder data yang sama. Sebelum pemutakhiran, ekspor percakapan HTML dan laporan bukti tersegel secara terpisah untuk referensi, dan cadangkan profil lama. Tidak ada impor otomatis. Lihat panduan untuk petunjuk rollback yang aman.
- Didasarkan ulang pada Microsoft FreeHand v0.2.0 Preview. Mempertahankan identitas desktop DG independen, updater, antarmuka Inggris/Ibrani, dan empat tema. Git for Windows tetap diperlukan; terminal menggunakan ConPTY native upstream alih-alih pywinpty.
- Delivery Guard 0.3.0 tetap opsional dan nonaktif secara default, dengan Review terbatas, Work/Verify inline deterministik, dan bukti lokal. Penalaran Persistent tidak didukung untuk Review terbatas. Penyegaran cache Anthropic berbayar tetap dinonaktifkan secara default dan dikecualikan dari Delivery Guard.
- Menyelaraskan penemuan percakapan Windows, Changes dan Undo ruang kerja, Git, lampiran, kesiapan sambutan, pelokalan, pembantu desktop, dan perubahan keamanan upstream. Memperbaiki dua asersi pengujian bukti yang selalu benar. Karya sambutan Ibrani menggunakan Gveret Levin dengan AI dalam urutan kiri-ke-kanan.
- Tidak ditandatangani hingga Azure Artifact Signing tervalidasi dan beroperasi. OffScript tetap sebagai pilot terpisah; pelokalan yang lebih luas adalah alur kerja terpisah.

## [0.1.6-win.4] - 2026-12-24

Berdasarkan Microsoft FreeHand v0.1.6.

- Halaman sambutan percakapan baru menampilkan tagline dua baris "Beri agen AI Anda kebebasan." / "Tetap pegang keputusan akhir." dalam tulisan gradasi yang ada. Dalam bahasa Ibrani, ditampilkan "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", dan pergantian bahasa mengganti tulisan.
- Berkas Windows Setup kini bernama `Freehand-DG-Windows-<version>-x64-Setup.exe`, dengan `.blockmap` yang cocok. Updater 0.1.6-win.3 menerima nama ini dan nama sebelumnya `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Pemutakhiran ke 0.1.6-win.4: 0.1.6-win.3 diperbarui otomatis ke 0.1.6-win.4. 0.1.6-win.2 dan sebelumnya tidak dapat diperbarui otomatis setelah penggantian nama Setup: jalankan `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` secara manual (pemutakhiran di tempat mempertahankan folder instalasi dan pengaturan), atau perbarui ke 0.1.6-win.3 terlebih dahulu lalu biarkan pembaruan otomatis. Versi Windows menguji kedua pemutakhiran manual di tempat, 0.1.6-win.3 ke 0.1.6-win.4 dan 0.1.6-win.2 ke 0.1.6-win.4, dengan draf dan preferensi desktop yang dibuat sebelum Setup dan diperiksa setelahnya. Pengenal aplikasi, folder profil, nama executable dan uninstaller, folder instalasi, dan Publisher tidak berubah.
- Delivery Guard menambahkan perintah bukti opsional yang dipanggil secara eksplisit (`/adadp-delivery-guard DG/1 evidence=...`). Perintah ini lokal dan deterministik, tidak pernah memanggil model, serta mempertahankan penerimaan pada HOLD.
- `evidence=seal` mencatat sidik jari SHA-256 persyaratan, revisi yang ditinjau (commit Git, perubahan working tree, dan berkas terdaftar), cakupan, dan pengecualian. Dengan `"review": "<run>"` perintah mengikat pada tanda terima tinjauan Delivery Guard dan mencatat ID tanda terima, masukan tinjauan yang tepat, serta hasil tinjauan host (bukti tinjauan terikat). Tanpa tanda terima tinjauan, ini merupakan penangkapan keadaan mandiri, dan hasil host adalah `CAPTURED`, tidak pernah `FINISHED`. Hasil host dan keputusan manusia dicatat terpisah; `evidence=approve` mencatat keputusan Anda, dan menolak menyetujui bukti kedaluwarsa.
- `evidence=status` dan tanda terima bukti selanjutnya menandai bukti kedaluwarsa saat commit, perubahan working tree, berkas yang ditinjau, atau persyaratan berbeda dari yang disegel.
- `evidence=export` menulis **laporan lokal siap PR** (Markdown) yang terikat pada commit tersegel, dilabeli untuk pull request saat Anda memasukkan nomornya. Ini bukan integrasi GitHub PR Artifacts: tidak ada yang diunggah atau ditulis ke GitHub. Penyuntingan rahasia dan path lokal dilakukan semaksimal mungkin, jadi pratinjau laporan (`{"preview": true}`, atau **Ekspor...** di laci) dan periksa sebelum berbagi.
- `evidence=checkwash` menjalankan **pemeriksaan integritas pengujian lokal (eksperimental)** opsional: pengujian yang dilompati, asersi tautologis atau selalu benar, asersi yang dihapus atau dilemahkan, nilai harapan yang diubah pada asersi (misalnya `0042` diubah menjadi `42`), dan pengujian tanpa asersi. Hasilnya `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` atau `INCOMPLETE`; tidak adanya temuan tidak membuktikan pengujian benar, dan integrasi CheckWash sebenarnya belum dievaluasi.
- `evidence=offscript` melampirkan catatan OffScript opsional yang disediakan operator dengan SHA-256, pengikatan commit, dan hasil lulus/gagal, serta menandainya kedaluwarsa ketika terkait commit lain. Ini merupakan catatan opsional yang disediakan operator; asal-usulnya tidak diverifikasi secara independen. OffScript sendiri tidak dijalankan; adaptor ditunda ke win.5. Tidak ada korpus eksternal yang disertakan.
- Host mengamati keadaan ruang kerja (Git `HEAD`, digest perubahan working tree, dan digest berkas proyek) sekitar awal tinjauan Delivery Guard serta ketika tinjauan berakhir. Penangkapan ini berjalan di latar belakang, di luar tenggat Delivery Guard: tidak pernah menunda pengaktifan timer, pembatalan tinjauan, atau penayangan tanda terima batas waktu. Ini merupakan keadaan ruang kerja yang diamati host, dipisahkan dari teks yang benar-benar ditinjau (masukan tinjauan tepat yang dikirim ke model, dicatat pada tanda terima tinjauan). Saat `evidence=seal` mengikat ke tanda terima tersebut, keadaan proyek saat penyegelan dibandingkan dengan snapshot saat tinjauan. Jika proyek berubah antara tinjauan dan penyegelan (misalnya revisi A ditinjau dan berkas diubah menjadi B sebelum penyegelan), segel ditandai **menyimpang dari tinjauan**: tetap kedaluwarsa, tidak ditampilkan sebagai mutakhir untuk tinjauan tersebut, dan tidak dapat disetujui sebagai tinjauan selesai untuk revisi itu. Jika keadaan ruang kerja yang diamati host dari awal atau akhir tinjauan hilang, tidak tersedia, atau belum selesai saat bukti disegel, pengikatan tidak terverifikasi dan bukti tidak lengkap. Penangkapan awal tinjauan hanya dianggap sebagai keadaan saat tinjauan jika selesai sebelum tinjauan dikirim ke model: host mencatat waktu penangkapan relatif terhadap pengiriman dan penyelesaian, dan penangkapan yang selesai kemudian (misalnya setelah tinjauan selesai) adalah pengamatan tertunda, bukan keadaan saat tinjauan terverifikasi, sehingga pengikatan tidak terverifikasi dan persetujuan sebagai tinjauan selesai atas revisi itu ditolak. Teks tepat yang dikirim tetap terikat secara independen. Laci dan laporan memisahkan **teks yang benar-benar ditinjau** (dikirim ke model), **keadaan ruang kerja yang diamati host** sekitar tinjauan, dan **keadaan proyek saat penyegelan** (ditangkap kemudian, saat bukti disegel).
- Kebijakan persetujuan (gagal secara tertutup): persetujuan ditolak selama segel kedaluwarsa, menyimpang dari tinjauannya, atau tidak lengkap, dan selama pemeriksaan advisori tercatat terakhir (pemeriksaan integritas pengujian lokal) tidak lengkap, hingga pemeriksaan tersebut dijalankan ulang tanpa ketidaklengkapan. Pemeriksaan advisori yang tidak pernah dijalankan tidak menghalangi persetujuan. Pemeriksaan advisori yang tidak lengkap tetap ditandai demikian saat penyegaran status. Persetujuan selalu keputusan manusia.
- Penyimpanan laporan memerlukan `expected_digest`, SHA-256 laporan pratinjau. Jika bukti berubah sejak pratinjau, penyimpanan ditolak, tidak ada yang ditulis, dan laporan harus dipratinjau lagi; berkas tersimpan persis byte pratinjau.
- **Lihat bukti** pada tanda terima membuka segel tanda terima itu sendiri; pada tanda terima tinjauan membuka segel terakhir yang terikat padanya. Setiap permintaan dan konfirmasi laci terikat pada percakapan dan segel atau tinjauan yang dipilih, sehingga respons tertunda atau konfirmasi setelah beralih percakapan, segel, atau tinjauan tidak pernah menampilkan atau mengubah bukti percakapan atau pilihan lain. Pada tanda terima tinjauan yang belum memiliki segel, **Lihat bukti** menampilkan **Tidak ada segel untuk tinjauan ini** dan memilih tinjauan itu terlebih dahulu pada formulir segel, bukan menampilkan segel selanjutnya yang tidak terkait. Sebelum segel pertama, laci mencantumkan tanda terima tinjauan yang dapat diikat segel pertama.
- Bukti gagal secara tertutup: pembacaan Git yang gagal, atau berkas pengujian yang hilang, tidak terbaca, atau bukan UTF-8, dicatat sebagai **tidak lengkap** alih-alih diff kosong atau berkas yang dilompati; bukti tidak lengkap tidak dapat disetujui. Kedaluwarsa hasil integritas pengujian membandingkan digest working tree yang dicatat serta commit.
- Laci **Bukti pengiriman** yang dapat diciutkan terbuka dari tombol **Bukti** di header percakapan atau **Lihat bukti** pada tanda terima Delivery Guard. Percakapan tetap terlihat di sampingnya, dalam bahasa Inggris dan Ibrani dan keempat tema. Laci menampilkan apakah bukti mutakhir, kedaluwarsa, atau tidak lengkap; menampilkan hasil host terpisah dari keputusan Anda (tertunda, disetujui, atau ditolak); menyimpan sidik jari dan cakupan di bawah **Sidik jari & detail cakupan**; serta menawarkan pemeriksaan advisori, **Periksa keadaan saat ini**, **Segel baru...**, **Catat persetujuan...**, **Tolak...**, dan **Ekspor...**. Obrolan biasa dan perintah bukti yang diketik tetap berfungsi seperti sebelumnya; persetujuan selalu keputusan manusia.

## [0.1.6-win.3] - 2026-12-24

Berdasarkan Microsoft FreeHand v0.1.6.

- Setup kini menampilkan karya Ribbon Freehand DG: halaman sambutan dan selesai menggunakan bilah samping Freehand DG, halaman wizard lainnya menggunakan header Freehand DG, dan program Setup dan uninstaller memakai ikon Ribbon. Judul wizard, halaman, dan nama tampilan terinstal menyebut Freehand DG.
- Instalasi baru per pengguna kini secara default menggunakan `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Instalasi yang ada mempertahankan folder tercatatnya (misalnya `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` dari 0.1.6-win.2) dan diperbarui di tempat.
- Pengenal aplikasi, folder profil, nama executable, nama berkas uninstaller, nama berkas Setup, dan feed pembaruan tidak berubah, sehingga instalasi yang ada mempertahankan data dan pintasan.
- Updater menerima penginstal dengan nama yang dipublikasikan `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` dan `Freehand-DG-Windows-<version>-x64-Setup.exe`, serta menolak nama berkas lain. Rilis ini masih memublikasikan nama yang ada.
- Delivery Guard Review menerima login ChatGPT tersimpan yang dapat disegarkan dalam pratinjau offline-nya, sesuai Pengaturan. Kirim eksplisit memperbarui token akses yang kedaluwarsa atau hilang; jika pembaruan gagal, tinjauan berhenti dengan HOLD dan meminta mencoba lagi atau masuk kembali.
- Tinjauan mempertahankan koneksi dan akun yang ditampilkan dalam pratinjaunya. Keluar, beralih akun, atau mengubah pengaturan koneksi antara pratinjau dan Kirim berhenti dengan HOLD alih-alih beralih ke kredensial lain.
- Perubahan login dan pembaruan token ChatGPT dari obrolan biasa dan Delivery Guard diserialkan, sehingga pembaruan tidak pernah memulihkan akun yang telah keluar atau menggunakan token penyegaran yang sama dua kali.
- Penginstal Windows tetap tidak ditandatangani hingga Microsoft Azure Artifact Signing tervalidasi dan terverifikasi.

## [0.1.6-win.2] - 2026-12-22

Berdasarkan Microsoft FreeHand v0.1.6. Freehand DG adalah edisi Windows yang dikelola secara independen.

- Repositori dan updater produksi pindah ke `adadp/freehand-dg`. Identitas instalasi, path profil, dan penamaan aset Setup tetap tidak berubah untuk pemutakhiran.
- Instalasi baru menawarkan tindakan penyiapan Git for Windows opsional yang tidak dicentang. Git dan Git Bash diperlukan; pembaruan dan instalasi senyap tidak pernah memulai unduhan Git.
- Panduan Inggris dan Ibrani menjelaskan pilihan Git Setup yang disarankan.
- Memulihkan tulisan Microsoft FreeHand dan animasi goresan pena asli, dengan transisi ke karya Ribbon dan wordmark Freehand DG.
- Mengetik perintah garis miring Delivery Guard membuka bantuan perintah tanpa mengirim; percakapan baru dapat diberi nama dan disimpan sebelum mengirim.
- Perisai Delivery Guard membuka Probe tanpa inferensi. Penulis pesan menampilkan rute sebenarnya dan tinjauan eksplisit atas apa yang akan dikirim.
- Tanda terima host terstruktur dan tindakan eksplisit Tinjau diff terpilih membedakan bukti lokal dari keluaran model.
- Git mempertahankan berkas terpilih saat penyegaran; Changes checkpoint dibedakan dari perubahan Git, termasuk keadaan tidak tersedia dan kosong.
- Label salin dan pindahkan lebih jelas, dengan semantik proyek dan berkas yang sama.
- Freehand DG memiliki ikon Ribbon dan identitas tampilan baru, mempertahankan identitas instalasi yang ada, dan memigrasi pintasan terkelola yang memenuhi syarat tanpa menimpa tautan yang tidak terkait.

## [0.1.6-win.1] - 2026-12-20

Berdasarkan [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Ini adalah port Windows tidak resmi; tidak ada rilis v0.1.5-win.9 terpisah yang dipublikasikan.

- Mempertahankan penguatan kredensial, pengalihan, Git, dan dependensi upstream v0.1.6 sambil menjaga isolasi snapshot Windows.
- Delivery Guard 0.3.0 tetap nonaktif secara default dengan Probe eksplisit, Review terbatas, serta Work dan Verify inline deterministik.
- Penyegaran cache Anthropic berbayar nonaktif secara default di Windows. Sesi biasa dapat mengaktifkannya melalui konfigurasi; giliran yang dilindungi tidak pernah menggunakannya.
- Changes, Revert berkas individual, dan Undo mempertahankan percakapan aktif serta membedakan kesalahan penyegaran dari daftar kosong.
- Kesiapan koneksi dan penyegaran latar belakang mempertahankan navigasi proyek yang tertunda; Tampilan diperbarui saat beralih antara bahasa Inggris dan Ibrani.
- Mencakup menu konteks Windows, bilah gulir tipis yang konsisten, serta panduan Inggris dan Ibrani yang diperbarui.

### Diperbaiki
- **Pembaruan perangkat lunak.** Panel catatan rilis menggunakan bilah gulir tipis bersama, jauh dari tepi kartu yang membulat. Posisi gulirnya dipertahankan selama pengunduhan.
- Perisai Delivery Guard di samping Lampirkan membuka panel dengan contoh, batas, serta Salin atau Sisipkan yang aman bagi draf. Tidak pernah mengirim pesan.
- Memperbaiki penempatan tanda terima Guard di seluruh halaman riwayat dan pencerminan kontrol gambar dan Git dalam bahasa Ibrani.
- Buka folder kerja menampilkan folder kerja percakapan saat ini di Windows File Explorer.
- Percakapan yang Anda beri nama atau sematkan dipertahankan dalam riwayat dan dapat ditemukan tanpa mengirim pesan. Ini juga berlaku untuk nama tersimpan yang sudah ada.
- Git Changes menampilkan teks yang tidak dilacak secara inline dan mempertahankan pilihan berkas dan diff terakhir.
- Simpan Salinan, Salin ke proyek, dan Pindahkan yang dikonfirmasi menerima path drive Windows absolut, termasuk spasi dan aksara Ibrani.

## [0.1.5-win.8] - 2026-12-15

Masih berdasarkan FreeHand v0.1.5. Rilis ini memperbaiki gaya dan tata letak bilah gulir.

### Diperbaiki
- **Bilah gulir.** Bilah gulir tipis tanpa panah kini dirender di seluruh aplikasi dan jendelanya, bukan hanya Pengaturan. Tema kontras Windows mempertahankan bilah gulir native.
- **Apa yang baru.** Bilah gulir detail berada di tepi jendela, dengan lebih banyak ruang antara daftar rilis dan bilah gulirnya.

## [0.1.5-win.7] - 2026-12-15

Masih berdasarkan FreeHand v0.1.5. Rilis penyelarasan kecil: repositori kini berada dalam organisasi `adadp`, jendela Apa yang baru yang dibuka oleh pembaruan adalah versi lengkap, dan bilah gulir tampak sama di mana-mana.

### Diubah
- **Rumah baru.** Repositori pindah dari `saharben/freehand-windows` ke [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). README, panduan, Tentang, pemberitahuan penginstal, dan alamat pembaruan mengarah ke sana; salinan terinstal tetap menemukan pembaruan, karena GitHub mengalihkan alamat lama dan ID aplikasi (`io.github.saharben.freehand-windows`) sengaja tidak berubah, sehingga Windows tetap mengenali pembaruan sebagai aplikasi yang sama.
- **Apa yang baru setelah pembaruan.** Kini sama dengan jendela **Bantuan → Apa yang baru**: setiap rilis di kiri, yang terbaru dipilih, tampilan sama. Sebelumnya hanya menampilkan rilis sejak versi lama Anda dan tanpa daftar.
- **Bilah gulir.** Setiap bilah gulir dalam aplikasi dan jendelanya (Apa yang baru, panduan, Tentang, jendela pembaruan) kini tipis dan halus seperti navigasi Pengaturan, tanpa tombol panah, di setiap tema.
- Pengujian: pengujian Tentang, panduan, pembaruan, bahasa, dan jendela Apa yang baru mengikuti pemilik baru dan jendela tunggal.

## [0.1.5-win.6] - 2026-12-12

Masih berdasarkan FreeHand v0.1.5. Rilis penguatan keamanan: memperketat tempat Freehand menangani masukan tak tepercaya dan memperbaiki dokumentasi keamanan dan pembaruan. Tidak menambahkan fitur.

### Keamanan
- **Server MCP (jarak jauh).** Server MCP jarak jauh tidak lagi dapat mengirim kredensial Anda ke tempat lain. Alamat pesan dan setiap pengalihan harus tetap pada origin (skema, host, dan port) yang Anda konfigurasi, alamat dengan nama pengguna atau kata sandi tertanam ditolak, dan koneksi yang membawa kredensial harus menggunakan HTTPS (HTTP biasa hanya diterima untuk alamat lokal seperti `localhost`). Berlaku untuk transport HTTP streamable dan SSE lama. Pesan kesalahan dan log instalasi tidak lagi mengulang alamat, header, atau nilai rahasia.
- **Penambahan server MCP meminta sekali dan mematuhinya.** Yang diinstal tepat seperti konfirmasi: jika detail berubah setelah ditinjau, instalasi ditolak dan Anda meninjau lagi. Entri registri yang digunakan adalah versi yang ditampilkan.
- **Arsip skill.** Impor skill lebih ketat: nama yang diperlakukan khusus oleh Windows (nama perangkat cadangan, titik atau spasi akhir, alternate data streams, nama pendek `~1`, `.git`), entri yang hanya berbeda kapitalisasi atau bentuk Unicode, konflik nama berkas dan folder, tautan dan entri khusus, serta folder skill terinstal yang berupa tautan atau reparse point semuanya ditolak sebelum ekstraksi. Pratinjau kedaluwarsa, dan jika penggantian skill gagal, skill asli dipertahankan.
- **Rahasia Windows.** Rahasia tetap di Windows Credential Manager. Penyimpanan berkas teks biasa Windows kini hanya berfungsi jika pengujian memintanya secara eksplisit (`FREEHAND_SECRET_STORE=file` bersama `FREEHAND_TEST_FILE_SECRETS=1`); jika tidak, Freehand menjelaskannya serta cara beralih, dan tidak pernah mengubah atau menghapus `secrets.json` yang ada.
- **Pembaruan.** Metadata pembaruan harus mendeskripsikan tepat satu penginstal dengan nama yang diharapkan, ukuran valid, dan SHA-512; yang lain tidak ditawarkan. Jika pemeriksaan selanjutnya gagal, pembaruan yang ditawarkan sebelumnya tidak lagi dapat diunduh dari data yang tidak diperiksa.

### Diubah
- **Pemeriksaan rilis.** Build menolak `latest.yml` atau `SHA256SUMS.txt` yang tidak persis seperti yang kami publikasikan, dan rilis produksi hanya dapat berjalan dari cabang default (pemantau upstream harian tetap bekerja).
- **Dokumentasi.** README, Panduan Freehand (Inggris dan Ibrani), SECURITY.md, pemberitahuan versi tidak resmi pada penginstal, dan catatan rilis kini menyatakan dengan jelas bahwa penginstal dan pembaruan tidak ditandatangani (checksum membuktikan integritas, bukan siapa penerbitnya), bahwa perintah agen berjalan dengan hak akun Anda dan tanpa sandbox, cara pembaruan otomatis bekerja, serta bahwa pelaporan kerentanan secara pribadi terbuka.
- Pengujian: pengujian origin, pengalihan, dan kredensial MCP terhadap server lokal, pengikatan pratinjau MCP dan penyuntingan rahasia, pengujian arsip serta penggantian skill, pengujian metadata dan keadaan updater, serta `scripts/verify-release.test.js` (kini bagian dari pengujian skrip build).

## [0.1.5-win.5] - 2026-12-12

Masih berdasarkan FreeHand v0.1.5. Satu perubahan kecil pada aplikasi (pemeriksaan pembaruan kini setiap jam), selebihnya rilis di balik layar tentang persiapan, pemeriksaan, dan publikasi versi Windows.

### Diubah
- **Pembaruan dicari setiap jam selama Freehand terbuka** (sebelumnya empat jam), sehingga versi baru muncul tanpa memulai ulang aplikasi. Pemeriksaan senyap pertama tetap 15 detik setelah mulai, dan komputer yang bangun dari tidur juga memeriksa jika pemeriksaan terakhir sudah satu jam. Pemeriksaan mengikuti sakelar **pemeriksaan otomatis**, tidak pernah tumpang tindih dengan pemeriksaan atau unduhan, berhenti setelah pembaruan diunduh dan menunggu (pemberitahuan **Mulai ulang untuk memperbarui** tampil hanya sekali), diam ketika offline dan mencoba lagi jam berikutnya, serta timernya tidak membuat aplikasi tetap berjalan. Pembaruan yang sudah ditawarkan (dengan unduhan otomatis nonaktif) tetap di layar selama pemeriksaan berikutnya. Interval adalah konstanta di `overlay/desktop/windows/updater.js` (`EVERY_MS`) yang dapat diganti pengujian.
- **Persiapan sumber.** Berkas yang ditambahkan port kini berada di `overlay/`, dan satu patch integrasi yang lebih kecil mengubah berkas upstream sendiri. `scripts/prepare-source.js` menerapkan keduanya secara ketat, serta menolak path overlay yang tidak aman sebelum penyalinan: path di luar checkout, symlink, `.git` dan nama pendek 8.3 seperti `GIT~1`, nama perangkat Windows (`CON`, `NUL`, `CONIN$`, `COM¹` dan lainnya, juga dengan spasi sebelum ekstensi), serta nama yang hanya berbeda kapitalisasi. Selain pemeriksaan pembaruan di atas, sumber yang disiapkan identik dengan build sebelumnya (tree win.4 adalah `888b1e1b2cf321c2d4785a171c6393a429a54b44` untuk upstream v0.1.5; rilis ini `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Pemeriksaan sebelum dan selama build.** Preflight Linux cepat berjalan terlebih dahulu (catatan rilis, persiapan sumber, pemeriksaan sintaksis, pengujian skrip kami sendiri). Build Windows kemudian berhenti kecuali klon tag upstream sendiri dan tree yang disiapkannya persis seperti yang dilihat preflight.
- **Alat build yang dipatok.** Citra runner Windows, Node.js, uv, Python, dan PyInstaller dipatok pada versi tepat, dan versinya dicetak di log.
- **Publikasi.** Rilis dibuat sebagai draf, nama, ukuran, dan SHA-256 setiap berkas yang diunggah diperiksa terhadap berkas hasil build, dan baru kemudian dipublikasikan dan ditandai Latest. Pelaksanaan yang gagal melaporkan apa yang dikonfirmasi GitHub tentang rilis, bukan menebak, dan rilis atau tag Git yang ada tidak pernah ditimpa.
- **Pemantau upstream.** Pencarian rilis yang gagal kini menghentikan pelaksanaan alih-alih dianggap "tidak ada rilis"; sisa rilis draf menghentikan pemeriksaan harian dan membuka (atau memperbarui) satu isu pelacakan, bukan gagal diam-diam.
- Pengujian: pemeriksaan per jam dalam `tests/desktop_update_window_windows.js` (timer palsu: interval, sakelar, tanpa tumpang tindih, pembaruan terunduh menghentikan pemeriksaan, kegagalan senyap, tidur), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js`, dan `report-draft-issue.test.js` (dengan `gh` palsu), serta lebih banyak kasus di `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Masih berdasarkan FreeHand v0.1.5.

### Ditambahkan
- **Opsi peluncuran.** **Pengaturan → Umum → Peluncuran** memiliki dua sakelar, keduanya nonaktif secara default dan disimpan untuk peluncuran berikutnya: **Mulai Freehand dalam jendela maksimal** dan **Mulai Freehand dalam layar penuh**. Keduanya tidak dapat berlaku sekaligus: mengaktifkan satu menonaktifkan yang lain, dan jika `state.json` yang diedit manual memiliki keduanya, layar penuh diutamakan. Jendela masih dibuat tersembunyi dengan warna tema dan ditampilkan setelah halaman digambar, sudah dimaksimalkan atau layar penuh, sehingga tidak berkedip. F11 meninggalkan layar penuh.
- **Jendela Apa yang baru**, mencontoh dialog Apa yang baru ADADP CAB. Terbuka sendiri saat peluncuran pertama setelah pembaruan (sesaat setelah jendela muncul) dan dari **Bantuan → Apa yang baru** (serta Pengaturan → Tentang → Apa yang baru). Dirancang seperti Tentang dan jendela pembaruan: bertema, kanan-ke-kiri dalam Ibrani, tanpa kilatan, tanpa tombol Tutup (Esc dan bilah judul menutupnya).
  - Untuk setiap rilis sejak versi asal, jendela mencantumkan dua bagian: **perubahan Freehand asli** (catatan rilis microsoft/FreeHand, ditampilkan pada rilis pertama berdasarkan tiap versi upstream) dan **perubahan versi Windows ini**: ditambahkan, diubah, diperbaiki. Dari menu, semua rilis dicantumkan. Versi berada di kolom di samping catatan, seperti dalam CAB.
  - Catatan ada dalam `whatsnew/releases.json` di repositori ini, berbahasa Inggris dan Ibrani, disalin ke aplikasi oleh build; `scripts/check-whatsnew.js` menggagalkan build jika tidak cocok dengan changelog ini.
  - Kotak centang footer **Tampilkan lagi saat peluncuran berikutnya** nonaktif setiap kali jendela terbuka, seperti dalam CAB. Menutup jendela dengan cara apa pun mencatat bahwa catatan versi ini telah dilihat, sehingga muncul sekali; mencentang kotaknya terlebih dahulu membuatnya muncul kembali saat peluncuran berikutnya.
  - Instalasi yang tidak memiliki catatan versi asalnya (0.1.5-win.3 tidak menyimpannya) dianggap berasal dari 0.1.5-win.3; instalasi baru tidak menampilkan apa pun.

### Diubah
- **Posisi jendela dipertahankan lebih baik.** Posisi tersimpan diperiksa terhadap layar yang terhubung (jendela yang tertinggal pada layar yang dicabut terbuka di layar utama, dan ukuran lebih besar dari layar diperkecil); yang diingat saat menutup adalah posisi jendela biasa, sehingga membatalkan maksimalisasi atau layar penuh mengembalikannya ke tempat semula.
- **Panduan Freehand** (Inggris dan Ibrani) kini membahas pengaturan pembaruan, jendela dan pemberitahuan, pemilih model, Tentang, opsi peluncuran, serta Apa yang baru.
- Pengujian: `tests/desktop_startup_windows.js` dan `tests/desktop_whatsnew_windows.js` (dua opsi dan saling mengecualikan, posisi tersimpan, kapan Apa yang baru tampil, fungsi kotak, jendela, catatan kedua bahasa) serta `scripts/check-whatsnew.test.js`. Smoke test penginstal mengambil gambar dua sakelar baru, Apa yang baru dalam Ibrani dan Inggris, serta memulai aplikasi dalam jendela maksimal dan layar penuh (dengan versi lebih lama yang tercatat, sehingga Apa yang baru terbuka sendiri).

## [0.1.5-win.3] - 2026-12-11

Masih berdasarkan FreeHand v0.1.5.

### Ditambahkan
- **Pembaruan seperti aplikasi desktop.** Freehand memeriksa rilis baru secara senyap saat mulai dan setiap empat jam, mengunduhnya di latar belakang, lalu menampilkan pemberitahuan kecil di atas footer bilah samping: **Pembaruan siap** dengan **Mulai ulang untuk memperbarui**. Pembaruan diinstal (senyap) saat Anda mengekliknya, atau saat keluar dari Freehand. Tidak ada kotak pesan yang mengganggu.
  - **Pengaturan → Umum → Pembaruan** memiliki dua sakelar, keduanya aktif secara default dan disimpan untuk peluncuran berikutnya: **Periksa pembaruan secara otomatis** dan **Unduh pembaruan secara otomatis di latar belakang**. Jika unduhan nonaktif, pemberitahuan menampilkan **Pembaruan tersedia** dan menawarkan **Unduh**.
  - **Jendela pembaruan.** **Bantuan → Periksa Pembaruan…**, **Periksa Pembaruan…** di baki, dan **Periksa pembaruan…** di Pengaturan membuka jendela yang dirancang seperti Tentang, sesuai tema dan kanan-ke-kiri dalam Ibrani, tanpa kilatan. Menampilkan pemeriksaan, mutakhir, pembaruan dengan versi dan catatan (**Unduh**, **Nanti**, **Catatan rilis**), progres unduhan, **Mulai ulang untuk memperbarui**, atau kesalahan dengan **Coba lagi** dan **Buka halaman unduhan**. Menggantikan kotak pesan sistem pada alur lama, termasuk alternatif "instal secara manual".
  - Penginstal hanya berjalan ketika layanan lokal tidak sibuk: dihentikan terlebih dahulu (draf disimpan), karena penginstal harus menggantinya. Jika tugas berjalan, **Mulai ulang untuk memperbarui** menyatakannya dan pembaruan tetap disimpan; keluar akan menundanya hingga lain kali.
  - Rilis ditemukan persis seperti sebelumnya (rilis GitHub repositori ini, `latest.yml`, SHA-512 penginstal), sehingga 0.1.5-win.2 dan versi lebih lama mendapat rilis ini melalui alur lamanya.
- Pengujian: `tests/desktop_update_window_windows.js` (sakelar dan defaultnya, jadwal, setiap keadaan, instalasi saat mulai ulang atau keluar hanya ketika layanan tidak sibuk, jendela pembaruan, dan bahwa versi win.2 menemukan rilis ini). Smoke test Ibrani mengambil gambar jendela pembaruan di setiap keadaan dalam Inggris dan Ibrani, pemberitahuan halaman dan sakelar, serta memeriksa bahwa penonaktifan sakelar disimpan dalam `state.json`.

### Diperbaiki
- **Ibrani: pemilih model tidak memiliki spasi di antara ikon model dan namanya** (pada daftar model dan chip penulis pesan). Ikon terkena aturan kiri-ke-kanan yang dimaksudkan untuk kode, sehingga marginnya jatuh pada sisi yang salah. Kini spasi dipertahankan pada kedua arah; Inggris tidak berubah.

### Diubah
- **Tentang lebih lebar (740 px) dan tidak memiliki tombol Tutup.** Setiap baris muat tanpa satu atau dua kata terbungkus (sanggahan satu kalimat per baris), dalam Inggris dan Ibrani; jendela mengikuti tinggi isinya. `Esc` dan tombol tutup bilah judul menutupnya.
- Sanggahan Ibrani diubah susunannya sehingga dua nama Latin tidak lagi saling menempel pada baris.

## [0.1.5-win.2] - 2026-12-11

Masih berdasarkan FreeHand v0.1.5. Rilis ini berfokus pada antarmuka.

### Diperbaiki
- **Panduan Freehand tidak lagi berkedip putih dalam mode gelap.** Jendela panduan sebelumnya terbuka putih dan berubah gelap satu detik kemudian. Kini terbuka tersembunyi dengan warna latar tema, mendapatkan tema, palet, bahasa, dan arah dalam alamatnya sehingga diatur dalam `<head>` sebelum render pertama (`desktop/windows/shared/boot.js`), dan ditampilkan saat `ready-to-show`. Jendela utama dan jendela Tentang baru terbuka dengan cara yang sama, dengan warna latar tema.

### Ditambahkan
- **Tata letak kanan-ke-kiri dalam Ibrani.** Saat Ibrani dipilih, seluruh halaman ditata kanan-ke-kiri (`<html dir="rtl" lang="he">`), dan langsung berubah ketika beralih bahasa, tanpa muat ulang. Inggris tidak berubah.
  - Stylesheet menggunakan properti logis (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) alih-alih kiri dan kanan, sehingga satu stylesheet melayani kedua arah. `rtl.css` kecil menangani sisanya: mencerminkan bilah samping, ikon arah (chevron, kembali, panel), sakelar, panah daftar tarik turun, dan bilah samping layar sempit.
  - Kode, path, terminal, diff, diagram Mermaid, tombol, dan nama model tetap kiri-ke-kanan. Pesan obrolan dan masukan mengikuti teksnya sendiri (`unicode-bidi: plaintext`), sehingga balasan Inggris tetap kiri-ke-kanan.
  - `direction.js` menetapkan bahasa dan arah sebelum render pertama, sehingga halaman tidak melompat.
- **Ibrani di mana-mana.** Setiap string yang terlihat pada antarmuka web dan shell desktop kini memiliki Ibrani, termasuk penjelasan panjang. Terdiri dari 60 entri kamus baru (8 lagi direvisi), 102 pola Ibrani untuk pesan yang dirangkai dari bagian (jumlah, nama, path), serta 32 string shell desktop baru (jendela Tentang, kesalahan updater, nama suara). Nama seperti Freehand, MCP, GitHub, Git, gh, `SKILL.md` dan model tetap dalam Inggris, dan path serta nama dalam kalimat Ibrani diisolasi agar tidak terbalik. Pengujian baru: `tests/web_hebrew_complete.js` gagal jika ada string antarmuka atau shell yang tidak memiliki Ibrani.
- **Dua tema: CAB Parchment dan Omarchy (Tokyo Night)** dengan warna aplikasi ADADP CAB. Berada di Pengaturan → **Tampilan** → **Tema** (dalam Ibrani: קלף CAB, Omarchy (לילה בטוקיו)) dan mewarnai halaman, daftar tarik turun dan opsinya, Pengaturan, Panduan dengan diagram Mermaid, serta Tentang. Setiap jendela terbuka dengan warna latar temanya.
- **Tentang Freehand adalah jendela tersendiri**, dirancang seperti Panduan alih-alih kotak pesan native: versi, versi dan commit upstream, catatan versi tidak resmi, hak cipta (ADADP AI LTD), dan tautan ke repositori, lisensi, serta pemberitahuan pihak ketiga. Mengikuti tema, terbuka tanpa kilatan, menggunakan Ibrani dan kanan-ke-kiri saat bahasanya Ibrani, dan ditutup dengan `Esc` atau **Tutup**.

### Diubah
- Pengaturan → **Tampilan** → **Tema** adalah daftar tarik turun (Sistem, Terang, Gelap, CAB Parchment, Omarchy).
- CI: smoke test Ibrani juga memeriksa halaman kanan-ke-kiri dengan kode kiri-ke-kanan, Panduan terbuka gelap, dan Tentang terbuka dalam Ibrani serta ditutup dengan Esc dan Tutup, serta mengambil gambar Pengaturan, kedua tema baru, dan Tentang dalam Ibrani dan Inggris. `tests/desktop_themes_windows.js` memeriksa tema, opsi jendela tanpa kilatan, dan tidak ada kiri/kanan fisik yang tersisa dalam stylesheet.

## [0.1.5-win.1] - 2026-12-10

### Diubah
- **Berdasarkan FreeHand v0.1.5** (microsoft/FreeHand, prarilis): pemadatan konteks sebagai pilihan terakhir saat ringkasan otomatis nonaktif, urutan kontrol terminal dihapus dari tampilan antarmuka terminal, penyalinan dengan tetikus di terminal mempertahankan teks seperti ditulis, `~/.freehand` (`FREEHAND_HOME`) dijaga privat (0700), server MCP persisten dimulai ulang setelah mogok dan melaporkan kesalahan socket sebagai pesan, Undo penggantian nama yang hanya berbeda kapitalisasi dan snapshot `index.lock` kedaluwarsa diperbaiki.
- Patch Windows di-porting ke versi tersebut. Dua konflik, keduanya diselesaikan secara manual:
  - `mcp.py`: alamat broker loopback TCP (`tcp:127.0.0.1:<port>:<secret>`) dipertahankan dalam `_sock_call` upstream yang ditulis ulang, dengan pemeriksaan batas waktu upstream serta pembungkusan batas waktu dan kesalahan socket sebagai `McpError`. Peluncuran tersembunyi, pencarian `npx.cmd`, serta penanganan `${secret:}`/`${gh:token}` tidak berubah; server persisten yang dimulai ulang dimulai dengan peluncuran tersembunyi yang sama. (Proxy persisten sendiri tetap khusus POSIX: memerlukan socket Unix.)
  - `snapshots.py`: shim penguncian (`fcntl` pada POSIX, `msvcrt` pada Windows) dan peluncuran `git` tersembunyi dipertahankan dalam `_git`/`_locked` baru, yang kini juga menghapus `index.lock` kedaluwarsa saat kunci dipegang.
- `~/.freehand` 0700 (#412): upstream memanggil `os.getuid()`, yang tidak dimiliki Windows, sehingga setiap peluncuran akan gagal. Pada Windows pemeriksaan dilewati (folder privat melalui ACL-nya).
- Ibrani: catatan pemadatan baru ("Context compacted: … → ~… tokens", dan "Context nearly full, compacted as a fallback: …") memiliki pola Ibrani (dan Tionghoa).

## [0.1.4-win.3] - 2026-12-09

### Diperbaiki
- **ACP, sisanya.** Menjalankan pengujian ACP upstream sendiri pada Windows menemukan tiga bug nyata, kini diperbaiki, dan empat asumsi dalam pengujian:
  - Klien yang berhenti membaca stdout membuat agen tetap terbuka: penulisan yang memblokir tidak dapat mengalami batas waktu. Thread pembantu kini melakukan penulisan dan penulis menyerah setelah `STALL_S`, seperti pada POSIX, sehingga agen berakhir dan tidak ada yang menunggu ruang.
  - Pemeriksaan proses pengujian menggunakan `os.kill(pid, 0)`, yang pada Windows mengakhiri proses (atau gagal dengan WinError 87), dan `$$` pada Git Bash bukan PID Windows. Kini menggunakan `tests/pidutil.py` dan `/proc/$$/winpid`.
  - Pengujian membandingkan `pwd` (path MSYS, `/c/Users/...`) dengan path Windows; kini menggunakan `pwd -W`. Pengujian "prompt taken first" mengimpor `fcntl` langsung; kini menggunakan shim penguncian yang sama dengan produk. Broker tidak memiliki folder socket privat pada Windows (mendengarkan pada 127.0.0.1 dengan rahasia), dan pemeriksaan path penanda menggunakan `/` saat Windows menggunakan `\`.
- CI menjalankan `test_acp.py` dan `test_acp_mcp.py` upstream sebagai pengujian wajib pada runner Windows.

## [0.1.4-win.2] - 2026-12-09

### Ditambahkan
- **ACP di Windows.** `freehand acp` berjalan: thread daemon membaca stdin (pipe Windows tidak dapat dipantau dengan `select()`), penulisan memblokir, dan jalur POSIX tidak berubah. Broker MCP sesi (`acp_mcp.py`) menggunakan port loopback dengan rahasia per sesi alih-alih socket Unix, karena Python di Windows tidak memiliki `AF_UNIX`. Pesan "tidak tersedia" pada 0.1.4-win.1 hilang.
  - Pengujian: `tests/test_windows_acp.py` memulai `freehand acp` melalui pipe nyata tanpa jendela konsol, melakukan inisialisasi, sesi baru, dan satu prompt; CI juga menjalankan `scripts/smoke-acp.js` terhadap `freehand.exe` terinstal, serta `test_acp.py` dan `test_acp_mcp.py` upstream sebagai informasi.
- **Ibrani, lebih lengkap.**
  - Menu aplikasi (Berkas, Edit, Tampilan, Jendela, Bantuan, dengan Panduan Freehand, Periksa Pembaruan…, dan Tentang Freehand), menu baki, dialog pembaruan dan pemulihan, serta jendela Tentang mengikuti bahasa halaman dan dibangun kembali ketika berubah (`desktop/windows/language.js`; halaman melaporkan bahasanya dengan `freehandDesktop.setLanguage`).
  - 138 string antarmuka tambahan yang belum memiliki entri Ibrani (pesan, dialog Git dan proyek, petunjuk pengaturan), serta kata-kata shell desktop sendiri.
  - **Panduan Ibrani:** `docs/FREEHAND-MANUAL.he.md`. Penampil membukanya saat bahasa Ibrani (Inggris jika tidak atau jika berkas hilang) dan menatanya kanan-ke-kiri hanya pada jendelanya sendiri, dengan blok kode dan diagram kiri-ke-kanan.
  - Jendela Tentang diterjemahkan; ini dialog native, sehingga tidak ditata kanan-ke-kiri.
- Panduan (Inggris dan Ibrani) dan changelog ini membahas ACP serta penambahan Ibrani.

## [0.1.4-win.1] - 2026-12-09

### Diubah
- **Berdasarkan FreeHand v0.1.4** (microsoft/FreeHand). Perubahan upstream: antarmuka browser tidak lagi menyimpan token dalam cookie (#289), sesi ACP (#228), worker MCP dimulai dari CLI bawaan aplikasi desktop (#348), matematika lebih baik dalam obrolan, penelusuran gambar di pratinjau, Undo dan rewind yang mempertahankan edit Anda sendiri, serta perbaikan model.
- Patch Windows di-porting ke v0.1.4: peluncur MCP stdio tetap menyelesaikan `npx` dan memulai tersembunyi, `${secret:...}` dan `${gh:token}` tetap berfungsi pada argumen, dan worker MCP sesi (`acp_mcp.py`) dimulai tersembunyi dalam grup prosesnya sendiri dan dihentikan dengan `taskkill /T`.
- `freehand acp` tidak berjalan di Windows pada rilis ini (menunggu pipe stdin dengan `select()`); menyatakannya lalu keluar. Diperbaiki di 0.1.4-win.2.
- Penggabungan undo/rewind baru dan pembacaan blob memulai `git` tanpa jendela konsol; pengujian konsol tersembunyi menangkap keduanya.
- String Ibrani untuk tombol pratinjau gambar baru. Panduan kini mendeskripsikan v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Ditambahkan
- **Bantuan → Panduan Freehand** (`F1`) dan **Pengaturan → Panduan Freehand** (setelah Tentang): panduan, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), dalam jendela tersendiri.
  - Berfungsi offline: marked, DOMPurify, dan Mermaid disertakan (`vendor/manual/`, diperiksa oleh build terhadap `SHA256SUMS`, lisensi disertakan). Tidak ada yang dimuat dari jaringan.
  - Menyanitasi HTML, membuka tautan web di browser default, menggulir tautan `#` dan daftar Isi, menggambar tabel, kode, dan diagram Mermaid, serta mengikuti tema terang atau gelap aplikasi.
  - Pipeline Markdown mengikuti penampil `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Ibrani (עברית)** dalam Pengaturan → Tampilan → Bahasa, melalui tabel berkunci teks Inggris (`i18n-he.js`), seperti tabel Tionghoa. Tanpa tata letak kanan-ke-kiri, dan bilah menu desktop tetap berbahasa Inggris.
- Pengujian: `tests/desktop_manual_windows.js` (item menu, entri Pengaturan, tautan, penampil offline, dan panduan yang dirender di Electron beserta semua diagramnya) serta `tests/web_hebrew.js` (cakupan tabel, nama dipertahankan Inggris, pergantian bahasa). CI: smoke test penginstal membuka panduan melalui Pengaturan.

## [0.1.3-win.3] - 2026-12-09

### Diperbaiki
- **Pengaturan → Skill → Impor… memuat .zip sebagai teks.**
  - Penyebab: Impor… membaca berkas apa pun yang dipilih dengan `file.text()` dan menaruhnya di editor "Tulis skill". Namanya berasal dari nama berkas dengan hanya `.md` dihapus, sehingga .zip tampil sebagai karakter kacau `PK…` bernama `android-kotlin-skill.zip`.
  - .zip, yang dideteksi melalui nama atau awalan `PK`, kini diarahkan ke penginstal skill yang menampilkan pratinjau sebelum instalasi apa pun.
  - Berkas lain yang bukan teks UTF-8 ditolak dengan pesan.
  - Nama berasal dari front matter SKILL.md; jika tidak, berasal dari slug nama berkas tanpa ekstensi.
  - Pemilih hanya menawarkan berkas Markdown.
- Teks keadaan kosong kini menyebut **Instal…** untuk .zip atau repositori GitHub.

### Ditambahkan
- **CI:** smoke test penginstal mengoperasikan Pengaturan → Skill pada aplikasi terinstal melalui protokol DevTools. Mengeklik **Impor…** dan **Instal… → Pilih .zip…**, menjawab pemilih berkas dengan `tests/fixtures/android-kotlin-skill.zip`, dan memeriksa bahwa skill diinstal secara utuh.

## [0.1.3-win.2] - 2026-12-09

### Ditambahkan
- **Minimalkan ke baki saat ditutup**, aktif secara default (Pengaturan → Umum):
  - Menutup jendela menyembunyikan Freehand menjadi ikon area notifikasi, dengan tooltip "Freehand (Unofficial Windows)".
  - Klik ikon untuk menampilkan jendela. Menunya memiliki Tampilkan Freehand, Periksa Pembaruan…, dan Keluar.
  - Saat jendela pertama kali disembunyikan, notifikasi sekali pakai menyatakan Freehand masih berjalan di baki.
  - Tindakan berikut tetap membuat aplikasi keluar: Keluar, Berkas → Keluar, Ctrl+Q, Windows dimatikan, serta mulai ulang dan instal pembaruan.
  - Memulai Freehand lagi menampilkan jendela tersembunyi.
- **Bantuan → Tentang Freehand:**
  - versi build dan versi, tag, serta commit upstream
  - pemberitahuan versi tidak resmi
  - tautan repositori
  - lisensi dan pemberitahuan pihak ketiga
- **Pengaturan → GitHub:**
  - mendeteksi gh dan Git for Windows beserta versinya, serta menginstal salah satunya dengan winget setelah konfirmasi
  - masuk dengan `gh auth login --web` (kode sekali pakai ditampilkan dan browser terbuka)
  - menampilkan akun, serta menawarkan `gh auth setup-git` dan keluar
  - sakelar menambahkan server MCP GitHub, yang tokennya berasal dari `gh auth token` setiap kali dipanggil dan tidak pernah disimpan oleh Freehand
- **Pengaturan → Server MCP → Tambahkan dari registri / repositori:**
  - mencari Registri MCP resmi, atau menerima URL repositori GitHub (kecocokan registri terlebih dahulu, jika tidak perkiraan dari berkasnya)
  - menambahkan server npm (`npx`), PyPI (`uvx`), OCI (`docker`), dan jarak jauh (`streamable-http`, `sse`)
  - menampilkan perintah tepat dan setiap pengaturan sebelum apa pun berjalan
  - menyimpan rahasia di Windows Credential Manager
  - menguji koneksi server dengan mendaftarkan alatnya
  - menawarkan instalasi Node.js, uv, dan Docker dengan winget
- **Pengaturan → Skill → Instal…:**
  - menginstal skill dari repositori GitHub, folder di dalamnya, atau .zip
  - mempratinjau skill dan memeriksa front matter-nya
  - menginstal seluruh folder setiap skill
  - menolak arsip yang memiliki traversal path atau tautan
- **Referensi konfigurasi MCP:**
  - `${secret:NAME}` (Credential Manager) dan `${gh:token}` diselesaikan ketika server dimulai, dan tidak pernah ditulis ke `config.json`
  - klien MCP mendukung transport HTTP+SSE yang lebih lama (`"transport": "sse"`)
- **CI:** smoke test penginstal mengamati dua peluncuran aplikasi biasa dan gagal jika jendela konsol muncul.

### Diperbaiki
- **Jendela cmd dapat berkedip saat aplikasi dimulai.**
  - Peluncur server kini dimulai tanpa konsol sama sekali (`DETACHED_PROCESS`).
  - Server latar belakang menyembunyikan konsol apa pun yang diberikan kepadanya.
- **Pemilih model sesi baru mencantumkan model yang sama dua kali** ("ChatGPT" dan "OpenAI").
  - Penyebab: koneksi OpenAI lama tanpa kunci beralih ke login ChatGPT.
  - Koneksi yang cocok dengan layanan, kredensial, dan model koneksi default tidak lagi ditampilkan sebagai grup.
- **Daftar tarik turun di Pengaturan tidak terbaca dalam tema gelap** (teks terang pada daftar putih Windows). Opsi kini mendapat warna tema.
- **Menghapus skill** kini menghapus seluruh foldernya (setelah konfirmasi), bukan hanya `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Ditambahkan
- Versi Windows x64 native pertama FreeHand v0.1.3: CLI, server latar belakang, dan aplikasi desktop, tanpa WSL, diperbarui dari rilis repositori ini.
