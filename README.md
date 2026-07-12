# Recon Toolkit

OSINT-інструмент для пошуку публічної інформації про нік, ім'я чи email.
Перевіряє наявність акаунтів на популярних платформах та генерує готові
Google Dork запити для поглибленого ручного пошуку. Всі результати
зберігаються локально в SQLite та можуть бути експортовані у JSON/CSV.

## Можливості

- Перевірка зайнятості ніку на 15+ платформах (GitHub, Instagram, Reddit, Telegram тощо)
- Генерація Google Dork запитів (LinkedIn, PDF-документи, витоки на Pastebin і т.д.)
- Локальна база SQLite з історією всіх сканувань
- Експорт звіту в JSON або CSV

## Встановлення

```bash
git clone https://github.com/<твій-нік>/recon-toolkit.git
cd recon-toolkit
pip install -r requirements.txt
```

## Використання

```bash
# Перевірити нік на всіх платформах
python recon.py --username ivan123

# Згенерувати Google Dork запити для імені/email
python recon.py --dork "Ivan Petrenko"

# Обидва режими одразу + експорт у CSV
python recon.py --username ivan123 --dork "ivan123@example.com" --export csv
```

## Технології

Python 3.10+, `requests`, `sqlite3`, `argparse`

## Дисклеймер

Інструмент призначений виключно для розвідки по собі або з явного
дозволу власника даних (self-OSINT, аудит власної цифрової присутності).
Не використовуй для переслідування, збору даних без згоди чи будь-якої
незаконної діяльності. Автор не несе відповідальності за неналежне
використання.

## Автор

Illya Ryshkovych — [GitHub](https://github.com/) · [Telegram](https://t.me/ryshkovychi)
