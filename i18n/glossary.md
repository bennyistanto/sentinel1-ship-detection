# Glossary of the Bahasa Indonesia edition

Terms chosen for the first translation (2026-12-09), from the home page and chapter titles that were already in
Indonesian. Extended with the terms the translators of Chapters 1 to 6 chose. Reviewed by the repository owner, a native speaker,
on 2026-12-10: the decisions of that review are below (section "Native review, 2026-12-10") and in the table, and
they override any earlier choice.

## Conventions

- Prose numbers: decimal comma, thousands dot (0,78; 1.050 crop; 3,22 x 10^-3). Versions keep dots (GDAL 3.12.3).
  Dates as in the English (2026-11-25); times of day: pukul 06.23 UTC. Cell outputs, code, equations and values typed
  into code stay as they are.
- The reader is *Anda*. *Kita* is the reader and the author working together; *kami* is the author alone (tests
  reported in the ledger).
- Chapter = Bab, section = bagian, ledger Lnn stays as it is. Project milestones (M1 to M4) are not named in the chapters: "test scenes" = citra uji, "the first test" = uji pertama.
- Polarisations VV and VH, product names (IW GRD, SAFE, COG), file names, tool names and field names stay as they are.
- **Quotations from published sources stay verbatim in English** inside the quotation marks; the sentence around
  them says the same in Indonesian. The data credit "Contains modified Copernicus Sentinel data 2026" stays in English.
- Translate faithfully: nothing added, nothing left out. Citations: dkk., hlm., Pers. for et al., p., Eq.

## Terms

| English | Indonesian |
|---|---|
| ship detection | deteksi kapal |
| radar image / scene | citra radar / citra |
| sea box / box | kotak laut / kotak |
| pass (ascending / descending) | lintasan (naik / turun) |
| backscatter / sigma nought | hamburan balik / sigma nought (σ⁰) at first mention, sigma nought after |
| calibration (table) | kalibrasi (tabel kalibrasi) |
| noise / noise removed / noise kept | derau / derau dihapus / derau dipertahankan |
| ground control point (GCP) | titik kontrol tanah (GCP) |
| thin plate spline | thin plate spline (stays in English) |
| warp (to UTM) | mengubah (ke UTM), *warp* explained once |
| land mask / sea mask / coastal buffer | mask daratan / mask laut / penyangga pantai |
| distance from land | jarak dari daratan |
| score (CFAR) / threshold | skor / ambang |
| ring of sea / guard square | cincin laut / kotak pengaman |
| bright sea / bright patch | laut terang / bercak terang |
| speckle | speckle (stays in English; *bintik* explained once) |
| object / point / target | objek / titik / target |
| candidate | kandidat |
| ghost (azimuth ambiguity) | bayangan palsu (ambiguitas azimut) |
| fixed structure | bangunan tetap |
| places that come back | tempat yang berulang |
| classic method / machine learning method | metode klasik / metode pembelajaran mesin |
| classifier / random forest / decision tree | pengklasifikasi / random forest / pohon keputusan |
| feature (measurement of a candidate) | ukuran (fitur) |
| training table / label / labeller | tabel pelatihan / label / pelabel |
| marked by eye | ditandai secara visual |
| random tile | petak acak |
| crop (image) / decoy, random crop | potongan citra (crop) / potongan acak |
| leave one scene out | sisihkan satu citra (leave one scene out) |
| recall / precision | recall / presisi (both explained once) |
| interval (95 %) | interval (95%) |
| control (in a blind test) | kontrol |
| blind test | uji buta |
| scheduled run / runner / workflow | eksekusi terjadwal / runner / workflow |
| history (of runs) | riwayat |
| checkpoint (section) | Checkpoint (kept in English: `## Checkpoint`) |
| troubleshooting | pemecahan masalah |
| What comes next | Selanjutnya |
| References | Referensi |
| Look before moving on. | Lihat dulu sebelum lanjut. |
| Learning objectives. | Tujuan pembelajaran. |
| Slow cell | Sel lambat |
| Before running | Sebelum menjalankan |
| Setup | Persiapan |
| Symptom / Cause / Fix | Gejala / Penyebab / Perbaikan |
| The method at a glance | Sekilas metode |
| detector / classic detector | detektor / detektor klasik |
| pass of the detector (first, second) | putaran (pertama, kedua); *lintasan* is kept for the satellite |
| daily run / scheduled run | eksekusi harian / eksekusi terjadwal |
| decision | keputusan |
| frozen (settings, run) | dibekukan (eksekusi yang dibekukan) |
| wavelength / incidence angle / slant range | panjang gelombang / sudut datang / jarak miring (*slant range*) |
| range / azimuth (image directions) | range / azimut |
| swath / sub-swath | swath / sub-swath (kept) |
| ground range | jarak tanah (*ground range*) |
| thermal noise / noise floor | derau termal / lantai derau |
| radar cross-section / cross-polarisation | penampang lintang radar / polarisasi silang |
| geolocation grid / annotation | grid geolokasi / anotasi |
| geotransform, transformer, overview | kept in English |
| longitude / latitude | bujur / lintang |
| nearest neighbour resampling | resampling tetangga terdekat |
| proximity map | peta kedekatan |
| mean / standard deviation / tail | rata-rata / simpangan baku / ekor |
| clutter | *clutter* (kept, italic) |
| false alarm rate | laju alarm palsu |
| covariance matrix / eigenvalue | matriks kovarians / nilai eigen |
| bow / stern | haluan / buritan |
| buoy / platform / wreck | pelampung / anjungan / bangkai kapal |
| share (proportion) | proporsi |
| labelled target / mark | target berlabel / tanda |
| leaf (of a tree) / seed | daun / seed |
| permutation importance / average precision | kepentingan permutasi / presisi rata-rata |
| Cohen's kappa / Clopper-Pearson interval | kappa Cohen / interval Clopper-Pearson |
| switch (on the map) | sakelar |
| run (noun: a run, the runs, list of runs) | eksekusi (eksekusi harian, daftar eksekusi, 0 eksekusi) |
| keep (retain, select) / save (to disk) | mempertahankan, dipertahankan / menyimpan, disimpan |
| cost (trade-off) / at the cost of recall | konsekuensinya / dengan mengorbankan recall |
| tuned (method, threshold) | disesuaikan |
| by hand | secara manual (hitungan manual) |
| e-mail | email |
| repository root | root repositori |
| mirrored (image) | terbalik seperti cermin |
| how the image is turned | orientasi citra |
| masks the land / the land is masked | membuat mask daratan / masking daratan dilakukan |
| layer (on the map) | Layer |

## Native review, 2026-12-10

Decisions from the repository owner's review. Apply them to new and retranslated text.

- **run (noun) = eksekusi.** Only the noun: *eksekusi harian*, *eksekusi terjadwal*, *eksekusi yang dibekukan*,
  *daftar eksekusi*. Verbs stay as they are: *menjalankan*, *dijalankan*, *jalankan*, *berjalan*. *dry run* stays in
  English. *Jalan* is not used for a run.
- **mask, not masker:** *mask daratan*, *mask laut*, *membuat mask daratan*, *masking daratan dilakukan dengan benar*.
- **keep vs save:** a detector or a run that keeps (retains) pixels, candidates or objects *mempertahankan* them
  (*hanya kekuatannya yang dipertahankan*, *pertahankan yang pertama*); a file or folder written to disk or kept in
  the repository is *disimpan*. Check the English each time.
- **cost** as a trade-off is *konsekuensinya* (*Apa konsekuensinya?*), never *harganya*; *at the cost of recall* is
  *dengan mengorbankan recall*. The money or compute cost of a run stays *biaya*.
- **tuned** is *disesuaikan*, not *disetel*. **by hand** is *secara manual*. **e-mail** is *email*.
- **Percent:** no space before % in prose (46%, 99,79%). Code, outputs and LaTeX stay as they are.
- **Seconds in prose:** *detik*, not *s* (8 sampai 11 detik, 141,9 detik), also in translated `#| fig-alt:` text.
  Code and outputs stay as they are.
- **Times of day on the map:** dot separator (23.03 UTC); pass directions *naik* / *turun*.
- **sigma nought:** *sigma nought (σ⁰)* at first mention in a chapter, *sigma nought* after; not *sigma nol*.
- **Checkpoint:** the section heading is `## Checkpoint`. Where that heading is the whole block, it is written
  `## Checkpoint {#checkpoint}`, because `build` refuses a block identical to the English (the attribute gives the
  same anchor the heading would get anyway).
- Other wording fixed in the review: *root repositori* (not *akar repositori*); *terbalik seperti cermin* (not
  *tercermin*); *menunjukkan orientasi citra ini* (not *bagaimana citra ini berputar*); *berkas* rather than *file*
  in prose; *tidak memiliki* rather than *tidak punya*; *bukan* rather than *alih-alih*.
