"""Exact USD spot pair identity. Old releases and policies remain BTC-only."""
import re

BTC = "BTC/USD"
KEYS = {"symbol", "asset_id"}


def pair(symbol, asset_id):
    if type(symbol) is not str or not re.fullmatch(r"[A-Z0-9]{1,32}/USD", symbol) or symbol == "USD/USD":
        raise ValueError("invalid USD crypto symbol")
    if type(asset_id) is not str or not (symbol == BTC and asset_id == "" or
            re.fullmatch(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", asset_id)):
        raise ValueError("paper asset ID required")
    return symbol, asset_id


def released(rec):
    if not KEYS.intersection(rec):
        return BTC, ""
    if not KEYS.issubset(rec) or not rec["asset_id"]:
        raise ValueError("both symbol and asset_id required")
    return pair(rec["symbol"], rec["asset_id"])


def endpoint(symbol):
    if type(symbol) is not str or not re.fullmatch(r"[A-Z0-9]{1,32}/USD", symbol) or symbol == "USD/USD":
        raise ValueError("invalid asset path")
    return "/v2/assets/" + symbol.replace("/", "%2F")


def asset_file(symbol):
    endpoint(symbol)
    return symbol.replace("/", "") + "_asset.raw"
