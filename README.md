# Username:Password Generator Bot

Bot Discord yang generate username + password acak (format `user:pw`) dan mengirim hasilnya sebagai file `.txt`.

## Jalankan di Termux

```bash
pkg update && pkg install python git
git clone <url-repo-kamu>
cd <nama-repo>
pip install -r requirements.txt
termux-wake-lock
python bot.py
```

Saat pertama jalan, paste **token bot** dan **ID/link channel tujuan**. Keduanya disimpan lokal
(`config.json`, `settings.json`) dan sudah masuk `.gitignore`, jadi tidak ikut ke GitHub.

## Setup bot Discord

1. https://discord.com/developers/applications → New Application → Bot → copy token
2. Aktifkan **Message Content Intent**
3. Invite ke server dengan permission: View Channel, Send Messages, Attach Files

## Perintah

| Perintah | Fungsi |
|---|---|
| `!gen 200` | kirim file `200username_random.txt` |
| `!auto on` / `!auto off` | auto kirim on/off |
| `!autocount 100` | jumlah akun per auto kirim |
| `!autohours 6` | interval auto kirim (jam) |
| `!pwlen 16` | panjang password (8–32) |
| `!setchannel` | channel ini jadi tujuan |
| `!status` | lihat pengaturan |

Untuk membatasi ke Administrator saja, ubah `REQUIRE_ADMIN = True` di `bot.py`.

## Jangan upload

Token dan file hasil generate jangan pernah di-commit. Kalau token bocor, reset di Developer Portal.
