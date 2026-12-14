import requests

from config import API_KEY, BASE_URL, MAX_PAGES, PAGE_LIMIT, WALLET, WALLET_ADDRESS


def fetch_transactions(wallet: str = WALLET) -> list[dict]:
    if not WALLET_ADDRESS.fullmatch(wallet):
        raise ValueError("Enter a valid Solana wallet address.")
    if not API_KEY:
        raise RuntimeError("Set HELIUS_API_KEY before fetching transactions.")

    url = f"{BASE_URL}/v0/addresses/{wallet}/transactions"
    params = {"api-key": API_KEY, "limit": PAGE_LIMIT}
    transactions = []

    for page in range(1, MAX_PAGES + 1):
        batch = _get_page(url, params)
        if not batch:
            break
        transactions.extend(batch)
        params["before"] = batch[-1]["signature"]
        print(f"  Page {page}: fetched {len(batch)} transactions")

    return transactions


def _get_page(url: str, params: dict) -> list[dict]:
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        batch = response.json()
    except requests.exceptions.RequestException as error:
        # Requests exceptions can include the URL and its API key.
        status = f" (HTTP {error.response.status_code})" if error.response is not None else ""
        raise RuntimeError(f"Could not fetch transactions from Helius{status}.") from None

    if not isinstance(batch, list):
        raise RuntimeError("Helius returned an unexpected transaction response.")
    return batch
