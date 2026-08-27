import os
import requests
from py_clob_client.client import ClobClient

HOST = "https://clob.polymarket.com"
CHAIN_ID = 137

MIN_PRICE = 0.65
MAX_PRICE = 0.80


def main():
    private_key = os.environ["POLYMARKET_PRIVATE_KEY"]
    funder = os.environ.get("POLYMARKET_DEPOSIT_WALLET")

    signature_type = int(
        os.environ.get("POLYMARKET_SIGNATURE_TYPE", "0")
    )

    kwargs = {
        "key": private_key,
        "chain_id": CHAIN_ID,
        "signature_type": signature_type,
    }

    if funder:
        kwargs["funder"] = funder

    client = ClobClient(HOST, **kwargs)

    # Authenticate
    client.set_api_creds(
        client.create_or_derive_api_creds()
    )

    response = requests.get(
        "https://gamma-api.polymarket.com/markets",
        params={
            "active": "true",
            "closed": "false",
            "limit": 100,
        },
        timeout=20,
    )

    response.raise_for_status()

    selected = []

    for market in response.json():

        if not market.get("active"):
            continue

        if market.get("closed"):
            continue

        for token in market.get("tokens") or []:

            if str(
                token.get("outcome", "")
            ).upper() != "YES":
                continue

            token_id = token.get("token_id")

            if not token_id:
                continue

            try:
                book = client.get_order_book(token_id)

                if not book.bids:
                    continue

                price = float(
                    book.bids[0].price
                )

                if MIN_PRICE <= price <= MAX_PRICE:
                    selected.append(
                        (
                            market.get(
                                "question",
                                "Unknown"
                            ),
                            price,
                        )
                    )

            except Exception as exc:
                print(
                    "Skipped market:",
                    exc
                )

    print("AUTHENTICATION OK")
    print(
        f"Qualifying markets: {len(selected)}"
    )

    for question, price in selected[:10]:
        print(
            f"YES {price:.4f} | {question}"
        )


if __name__ == "__main__":
    main()
