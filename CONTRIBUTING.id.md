# Berkontribusi

Terima kasih atas bantuan Anda. Koreksi, bab baru, dan terjemahan sangat diterima, dalam bahasa Indonesia
atau bahasa Inggris. English: [CONTRIBUTING.md](CONTRIBUTING.md).

Untuk perbaikan kecil (salah ketik, tautan rusak), sunting berkas langsung di GitHub dan buka pull request.
Untuk perubahan yang lebih besar, buka issue terlebih dahulu agar pekerjaan yang sama tidak dikerjakan dua kali.

## Persiapan

```bash
git clone https://github.com/bennyistanto/sentinel1-ship-detection.git
cd sentinel1-ship-detection
conda env create -f environment.yml
conda activate tutorial
python tools/site.py preview
```

Anda juga memerlukan [Quarto](https://quarto.org/docs/get-started/) 1.11 atau lebih baru di PATH. `preview`
membuka situs di peramban dan memuatnya ulang setiap kali Anda menyimpan berkas.

## Menulis atau mengubah sebuah bab

- Mulai bab baru dengan `python tools/new_chapter.py NN nama "Judul" --lang id` (tanpa `--lang id` untuk
  bahasa Inggris, `--qmd` untuk halaman tanpa kode). Bab itu ditambahkan ke `tutorial.yml`; sunting
  `summary`-nya di sana.
- Ikuti susunan dan gaya penulisan di Bab 2, "Writing a chapter": front matter dengan `glance`, tujuan
  pembelajaran, bagian bernomor, "Lihat dulu sebelum lanjut" setelah keluaran, checkpoint di akhir,
  pemecahan masalah, dan bagian selanjutnya.
- **Ukur atau kutip.** Setiap angka dan fakta berasal dari keluaran sel di bab yang sama atau dari baris
  `ledger.md`, dirujuk dalam teks sebagai "ledger L1". Tambahkan barisnya dulu, baru kalimatnya.
- Beri setiap gambar teks alternatif: baris `#| fig-alt: "..."` di awal sel yang menggambarnya.
- Sebelum melakukan commit notebook, mulai ulang kernel dan jalankan semua sel, agar keluaran yang
  tersimpan lengkap dan berurutan. Jangan masukkan data ke repositori, kecuali berkas kecil di `sample-data/`.

## Memperbaiki atau melengkapi terjemahan

Bab-bab bahasa Indonesia di `id/` dibangun oleh alat, jadi jangan disunting langsung. Teksnya ada di
`i18n/id/chNN.yml`, berdampingan dengan bahasa Inggrisnya di `i18n/en/chNN.yml`; istilah yang disepakati ada di
[`i18n/glossary.md`](i18n/glossary.md).

1. Ubah teks bahasa Indonesia di `i18n/id/chNN.yml`.
2. `python tools/i18n.py build NN` menulis babnya. Kode dan keluarannya disalin dari notebook bahasa Inggris.
3. `python tools/translations.py` menunjukkan apakah setiap terjemahan sudah mutakhir.

Bab yang belum diterjemahkan dimulai dengan `python tools/i18n.py start NN`, yang menulis kedua berkas dengan teks
bahasa Inggris di tempatnya, untuk diganti penerjemah satu per satu. Bila bahasa Inggrisnya berubah, build berhenti dan
menyebut bagian yang perlu diterjemahkan ulang. Rinciannya: [`i18n/README.md`](i18n/README.md).

## Sebelum membuka pull request

```bash
python tools/site.py render
```

Perintah ini menyiapkan halaman yang dibuat otomatis, memeriksa ukuran notebook, merender situs, dan
memeriksanya. Hasil akhirnya harus `check_site: ok`. Pemeriksaan yang sama berjalan di GitHub untuk setiap
pull request.

## Berkas yang tidak perlu Anda sunting

`tools/prepare.py` menulis berkas-berkas berikut sebelum setiap render, dan berkas-berkas itu tidak di-commit:
`_nav.yml`, `_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`. Sunting `tutorial.yml` dan `ledger.md` saja.
