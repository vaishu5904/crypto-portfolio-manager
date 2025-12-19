import requests
import time

CACHE = {}
CACHE_TTL = 30  # Cache for 30 seconds
BASE_URL = "https://api.coingecko.com/api/v3"


def fetch_from_coingecko(symbols, currency):
    ids = ",".join(symbols)

    url = (
        f"{BASE_URL}/coins/markets"
        f"?vs_currency={currency}&ids={ids}&order=market_cap_desc"
    )

    try:
        response = requests.get(url, timeout=10)
        data = response.json()
    except Exception:
        return {}

    # If API returns an error or unexpected format, return empty dict
    if not isinstance(data, list):
        return {}

    result = {}
    for coin in data:
        if not isinstance(coin, dict):
            continue
        coin_id = coin.get("id")
        if not coin_id:
            continue
        result[coin_id] = {
            "id": coin_id,
            "symbol": coin.get("symbol", "").lower(),
            "name": coin.get("name", coin_id.capitalize()),
            "price": coin.get("current_price", 0),
            "change_24h": coin.get("price_change_percentage_24h", 0),
            "icon": coin.get("image", "/static/default_icon.png"),
        }

    return result

def normalize_coin_id(user_input: str):

    """
    Converts user-entered coin name/symbol to CoinGecko ID, with fallback to CoinGecko's coin list.
    """
    mapping = {
        # Bitcoin
        "btc": "bitcoin",
        "bitcoin": "bitcoin",
        # Ethereum
        "eth": "ethereum",
        "ethereum": "ethereum",
        # Tether
        "usdt": "tether",
        "tether": "tether",
        # Dogecoin
        "doge": "dogecoin",
        "dogecoin": "dogecoin",
        # Cardano
        "ada": "cardano",
        "cardano": "cardano",
        # Polkadot
        "dot": "polkadot",
        "polkadot": "polkadot",
        # Solana
        "sol": "solana",
        "solana": "solana",
        # Add more common mappings as needed
    }
    key = user_input.lower().strip()
    if key in mapping:
        return mapping[key]
    # Fallback: try to resolve using CoinGecko's coin list
    coin_id = get_coingecko_id_from_symbol(key)
    return coin_id if coin_id else key


# Cache CoinGecko coin list for dynamic mapping
COIN_LIST_CACHE = {"timestamp": 0, "data": []}
COIN_LIST_TTL = 3600  # 1 hour

def get_coingecko_id_from_symbol(symbol):
    now = time.time()
    if (now - COIN_LIST_CACHE["timestamp"]) > COIN_LIST_TTL or not COIN_LIST_CACHE["data"]:
        try:
            resp = requests.get(f"{BASE_URL}/coins/list", timeout=10)
            COIN_LIST_CACHE["data"] = resp.json()
            COIN_LIST_CACHE["timestamp"] = now
        except Exception:
            return None
    symbol = symbol.lower()
    # Try exact symbol match first
    for coin in COIN_LIST_CACHE["data"]:
        if not isinstance(coin, dict):
            continue
        if coin.get("symbol", "").lower() == symbol:
            return coin.get("id")
    # Try id match
    for coin in COIN_LIST_CACHE["data"]:
        if not isinstance(coin, dict):
            continue
        if coin.get("id", "").lower() == symbol:
            return coin.get("id")
    return None



def get_prices(symbols, currency="inr"):

    # Map user symbols to CoinGecko IDs
    ids = []
    symbol_to_id = {}
    for s in symbols:
        coin_id = normalize_coin_id(s)
        ids.append(coin_id)
        symbol_to_id[s] = coin_id

    current_time = time.time()

    # Cache
    if (
        "timestamp" in CACHE
        and CACHE.get("currency") == currency
        and (current_time - CACHE["timestamp"]) < CACHE_TTL
        and set(CACHE.get("ids", [])) == set(ids)
    ):
        # Map back to original symbols
        return {s: CACHE["data"].get(symbol_to_id[s], {"price": 0}) for s in symbols}

    data = fetch_from_coingecko(ids, currency)

    if data:
        CACHE["timestamp"] = current_time
        CACHE["currency"] = currency
        CACHE["data"] = data
        CACHE["ids"] = ids

    # return mapped data by original symbol
    return {s: CACHE.get("data", {}).get(symbol_to_id[s], {"price": 0}) for s in symbols}




def get_coin_data(symbol, currency="inr"):
    coin_id = normalize_coin_id(symbol)
    data = get_prices([coin_id], currency)
    return data.get(coin_id)


import requests

def get_top_50_coins(currency="inr"):
    url = "https://api.coingecko.com/api/v3/coins/markets"

    params = {
        "vs_currency": currency,
        "order": "market_cap_desc",
        "per_page": 50,
        "page": 1,
        "sparkline": False
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        # 🔒 SAFETY CHECK
        if not isinstance(data, list):
            print("CoinGecko unexpected response:", data)
            return []

        coins = []
        for coin in data:
            coins.append({
                "id": coin.get("id"),
                "symbol": coin.get("symbol", "").upper(),
                "name": coin.get("name"),
                "price": coin.get("current_price"),
                "icon": coin.get("image")
            })

        return coins

    except Exception as e:
        print("Error fetching top 50 coins:", e)
        return []



def get_market_pulse(currency="inr"):
    # Fixed top coins (safe, no user input)
    coins = ["bitcoin", "ethereum", "tether", "binancecoin", "solana"]

    data = get_prices(coins, currency)
    pulse = []

    for c in coins:
        info = data.get(c, {})
        pulse.append({
            "name": c.capitalize(),
            "symbol": c[:3].upper(),
            "price": round(info.get("price", 0), 2),
            "change": round(info.get("change_24h", 0), 2)
        })

    return pulse


