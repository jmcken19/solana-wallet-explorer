# Solana Wallet Bubble Map

Live: https://solana-wallet-explorer.onrender.com/

Paste a Solana wallet: see its holdings as a 3D bubble map, every token in a searchable list, and its latest transactions.<br>
From this

<img width="699" height="325" alt="sql" src="https://github.com/user-attachments/assets/05f9b033-57c7-44f2-934f-f5343fa46503" />
<br>To this with claude code
<img width="882" height="787" alt="image" src="https://github.com/user-attachments/assets/fb00a5c4-bf1b-4e7c-9316-b791ffc8046a" />
<Latest update>
<img width="1895" height="901" alt="Screenshot 2026-12-14 115024" src="https://github.com/user-attachments/assets/c82a1bef-ca6c-4462-b199-4efbf8e3fa2e" />


Tech Stack: Python 3.x · Helius DAS (`searchAssets`) + Enhanced Transactions API · Jupiter Price API v3 · Three.js

Features: Live holdings, names and USD prices in one Helius call (Jupiter fills in prices Helius lacks) · 3D bubble map of token holdings · Clickable token detail panel · Stats: Total Value, SOL Balance, Token Balance · Top-10 map with group bubbles for big wallets · Holdings table with search, sort and CSV · Latest 100 transactions

`server.py` is the web app (one JSON endpoint: `/api/wallet?address=`). `main.py` / `runner.py` are the original Postgres CLI and need `DATABASE_URL`; the site doesn't use them.

MVP status and open questions: [docs/MVP-POLISH.md](docs/MVP-POLISH.md).
