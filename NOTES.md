# NOTES — Draw the Cutest Puppy (batch 38)

- Bounty: `u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8` — "Draw the Cutest Puppy", $2
- Deadline: Senin 7 Des 2026 03:35 WIB (20:35Z 6 Des 2026)
- OpensAt: 5 Des 2026 20:37:04Z — sudah buka saat build dimulai
- Akun: @rapid-pika-70, wallet `8QhbYm7kNGpZ2FsrtVL1unDtK2KE7pcKcfXRfnZKu4jr`
- Repo: `cutest-puppy-code-38` (GitHub owner Shanumameyra; repo belum dibuat — finisher)
- Entry fee: $2 prize, bounty gambar tanpa fee (verifikasi fee via API adalah tugas koordinator/finisher; builder tidak memanggil API)

## Gambar

Anak anjing kartun di padang rumput yang cerah: kepala besar krem, telinga
coklat terkulai, satu bercak mata coklat, mata oversize berkilau dengan
highlight putih, pipi merona pink, lidah pink menjulur, kalung merah dengan
lonceng emas, cakar depan mungil berjari, ekor bergoyang berujung krem.
Latar: matahari, awan, hati melayang, kilau bintang, bunga daisy, dan mainan
tulang di rumput. 100% digambar dari kode (shapes/prosedural, seeded LCG),
tanpa foto atau aset luar.

## Verifikasi

- Program: `main.py`, Python STDLIB SAJA (`math`, `os`, `struct`, `zlib`).
  Tidak mengimpor Pillow; Pillow hanya dipakai lokal untuk cek dimensi.
- Determinisme — 2 run, sha256 identik:
  - `0767f8f1c48e1c01a8ec01c5b58ccb9234cf972cc81fbb214a57c3f13ba5b234`
  - run1 = run2 = 50.646 byte
- Dimensi: 768×768 px, mode RGB — di bawah gate (≤1 MiB / 1.048.576 byte, ≤1024×1024).
- Runtime lokal: ~2 detik per run (Python 3.12.3).
- Read-only guard: diuji dengan `ENTRY_OUT` ke direktori yang tidak ada
  (`/tmp/does-not-exist-xyz/entry.png`) — program menangkap OSError dan
  menulis `entry.png` di cwd dengan sha256 yang sama. (Uji chmod 555 tidak
  memicu fallback karena proses berjalan sebagai root.)
- Cek visual (saya melihat sendiri PNG hasil render, 3 iterasi):
  - Iterasi 1: anak anjing sudah terbaca jelas; ekor tampak seperti blob
    coklat + blob krem yang terpisah.
  - Iterasi 2: ekor digeser — masih ada celah antara ujung krem dan badan ekor.
  - Iterasi 3 (final): ekor diganti satu kurva bezier tebal dari tepi badan
    + lingkaran krem di ujung — ekor kini menyambung dan terbaca sebagai
    ekor bergoyang. Kepala/telinga/mata/hidung/cakar/lidah/kalung semua
    jelas; komposisi rapi, warna hangat. Diterima sebagai final.

## File repo

- `main.py` — program entry (stdlib saja)
- `README.md` — deskripsi + 3 badge live make.fun
- `LICENSE` — MIT (`SPDX-License-Identifier: MIT`)
- `.makefun/owner.json` — wallet @rapid-pika-70
- `NOTES.md` — file ini
