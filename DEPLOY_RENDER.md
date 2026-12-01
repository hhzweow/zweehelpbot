# Render / hosting eslatmasi

Loyiha hozir SQLite ishlatadi. Render ephemeral diskida restart yoki deploy vaqtida baza yo‘qolishi mumkin. Doimiy disk qo‘llab-quvvatlanadigan tarif yoki doimiy saqlashli hostingdan foydalaning. PostgreSQL adapteri ushbu versiyada mavjud emas.

1. GitHub repository yarating va `.env` faylini yuklamang.
2. Hosting muhitida `pip install -r requirements.txt` buyrug‘ini build bosqichiga kiriting.
3. Start command: `python main.py`.
4. Environment variables: `BOT_TOKEN`, `OWNER_ID=7602624563`, `DATABASE_PATH`, kerak bo‘lsa `OPENAI_API_KEY`, `API_ID`, `API_HASH`, `SESSION_ENCRYPTION_KEY`.
5. Multi Account ishlatadigan bo‘lsangiz, doimiy disk va maxfiy kalitlarni himoyalash zarur.

Bepul hosting 24/7 ishlashni kafolatlamaydi; xizmat uxlab qolishi, restart bo‘lishi yoki lokal ma’lumotni yo‘qotishi mumkin.
