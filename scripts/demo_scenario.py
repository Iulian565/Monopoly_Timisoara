#!/usr/bin/env python3
import json
import sys
import urllib.error
import urllib.request


BASE_URL = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000/api"


def request(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        raise RuntimeError(f"{method} {path} -> {exc.code}: {body}") from exc


def ok(label, method, path, payload=None):
    status, body = request(method, path, payload)
    print(f"OK {status} - {label}")
    return body


def main():
    demo = ok("reset demo game", "POST", "/games/demo/reset")
    game_id = demo["gameId"]
    player1_id = demo["player1Id"]
    player2_id = demo["player2Id"]
    property_id = demo["propertyId"]

    ok("read game settings", "GET", f"/games/{game_id}/settings")
    ok("read board tiles", "GET", "/board/tiles")
    ok("read properties", "GET", "/properties")
    ok("read players", "GET", f"/games/{game_id}/players")
    ok("read game state", "GET", f"/games/{game_id}/state")

    bought = ok(
        "player 1 buys property",
        "POST",
        f"/games/{game_id}/properties/{property_id}/purchase",
        {"playerId": player1_id},
    )
    if bought["owner_player_id"] != player1_id:
        raise AssertionError("Property was not bought by player 1.")

    player1_properties = ok("verify player 1 ownership", "GET", f"/games/{game_id}/players/{player1_id}/properties")
    if not any(item["property_id"] == property_id for item in player1_properties):
        raise AssertionError("GET did not confirm player 1 ownership.")

    transferred = ok(
        "transfer property to player 2",
        "POST",
        f"/games/{game_id}/properties/{property_id}/transfer",
        {"fromPlayerId": player1_id, "toPlayerId": player2_id},
    )
    if transferred["owner_player_id"] != player2_id:
        raise AssertionError("Property was not transferred to player 2.")

    player2_properties = ok("verify player 2 ownership", "GET", f"/games/{game_id}/players/{player2_id}/properties")
    if not any(item["property_id"] == property_id for item in player2_properties):
        raise AssertionError("GET did not confirm player 2 ownership.")

    ok("read final game state", "GET", f"/games/{game_id}/state")
    print("DONE - demo scenario completed with automatic property transfer.")


if __name__ == "__main__":
    main()
