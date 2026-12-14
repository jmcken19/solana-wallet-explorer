# Solana Wallet Explorer

[Open the live explorer](https://solana-wallet-explorer.onrender.com/)

Paste a Solana wallet address or pick a sample wallet to explore its token holdings, recent transfers, and transaction history.

## Features

- **Holdings map** shows the wallet's total value as the sun and its largest token holdings as orbiting planets. Switch between the top 10, 25, or 50 tokens and select a planet to see token details.
- **Holdings table** shows SOL and token balances with USD prices where available. Search and sort the table, hide unpriced tokens, or download the holdings as a CSV.
- **Money Flow (beta)** maps incoming and outgoing SOL and token transfers from the latest 100 transactions. Select a counterparty to see transfer details or look up that wallet.
- **Recent Transactions** shows the latest 100 transactions in batches of 10.

## Run locally

With Python 3 installed, run this from the repository root.

```sh
python -m pip install -r requirements.txt
```

Create a `.env` file in the repository root. A Helius API key is required. The Jupiter API key is optional and helps price tokens that Helius leaves unpriced.

```dotenv
HELIUS_API_KEY=your_helius_key
JUPITER_API_KEY=your_jupiter_key
```

```sh
python server.py
```

Open [http://localhost:5000](http://localhost:5000).

## How it works

Python serves the Three.js frontend and provides wallet data at `/api/wallet?address=<solana-address>`. The server fetches holdings through Helius DAS and transactions through the Helius Enhanced Transactions API. Jupiter Price API v3 fills in missing token prices when available. Render uses `/healthz` to check that the web service is up.

The original PostgreSQL CLI (`main.py` and `runner.py`) requires `DATABASE_URL`. Running the web app only requires the Helius key.

See the [November 2026 MVP notes](docs/MVP-POLISH.md) for earlier implementation decisions.

<details>
<summary>Early project screenshots</summary>

The original SQL workflow and an early explorer built with Claude Code.

<img width="699" height="325" alt="Original SQL workflow" src="https://github.com/user-attachments/assets/05f9b033-57c7-44f2-934f-f5343fa46503" />

<img width="882" height="787" alt="Early wallet explorer" src="https://github.com/user-attachments/assets/fb00a5c4-bf1b-4e7c-9316-b791ffc8046a" />

</details>
