"""Small client example for the deployed Patch Notes API: the main journey, end to end.

    python client/example.py https://se480-aidan-service.onrender.com

A player registers, reads a game's latest major-update patch notes from Steam,
posts a summary of them, and lists the summaries other players have posted.
Then the same summary is posted again, to show the 409 a person would read.
Each step prints the response's X-Request-ID, which finds its line in the log.
Running it again is safe: an existing user or summary is reused.
"""

import argparse
from typing import Any

import httpx2 as httpx

GAME_ID = "899770"  # Last Epoch
STEAM_ID = "76561198000000000"  # an example Steam ID, not a real account
SHOWN = 160  # characters of long text to print


def _short(value: Any) -> Any:
    if isinstance(value, str) and len(value) > SHOWN:
        return value[:SHOWN] + "..."
    return value


def _show_result(label: str, response: httpx.Response) -> Any:
    """Print a response in a form useful to a person running the example."""

    request_id = response.headers.get("X-Request-ID", "-")
    print(f"\n{label}: HTTP {response.status_code}  (X-Request-ID {request_id})")
    if response.status_code == 204:
        return None
    body: Any = response.json()
    if response.is_error:
        print(f"  title: {body.get('title', 'Request failed')}")
        print(f"  detail: {body.get('detail', 'No further details.')}")
        if body.get("errors"):
            print(f"  errors: {body['errors']}")
        if body.get("conflicts_with"):
            print(f"  conflicts_with: {body['conflicts_with']}")
    elif isinstance(body, list):
        print(f"  {len(body)} item(s)")
        for item in body[:3]:
            print(f"  - { ({k: _short(v) for k, v in item.items()}) }")
    else:
        print(f"  body: { ({k: _short(v) for k, v in body.items()}) }")
    return body


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Patch Notes API example.")
    parser.add_argument(
        "base_url",
        help="API base URL, for example https://se480-aidan-service.onrender.com",
    )
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")

    print("A sleeping service may take a moment to wake up.")
    try:
        with httpx.Client(base_url=base_url, timeout=60.0) as client:
            # 1. Register, or find the user an earlier run registered.
            user_payload = {"first_name": "Example", "last_name": "Client", "steam_id": STEAM_ID}
            created = client.post("/v1/users", json=user_payload)
            user = _show_result("Register a user", created)
            if created.status_code == 409:
                users = client.get("/v1/users").json()
                user = next(u for u in users if u["steam_id"] == STEAM_ID)
                print("  already registered by an earlier run; using that user")

            # 2. Read the game's latest major-update patch notes from Steam.
            notes = _show_result(
                "Steam patch notes for Last Epoch",
                client.get("/v1/steam-patch-notes", params={"game_id": GAME_ID}),
            )
            latest = notes[0] if isinstance(notes, list) and notes else None

            # 3. Post a summary of the latest one.
            summary_payload = {
                "user_id": user["user_id"],
                "game_id": GAME_ID,
                "title": "What changed, in short",
                "text_content": "A new season and a new class; see the full notes for balance changes.",
                "update_version": latest["update_version"] if latest else "1.0.0",
            }
            if latest:
                summary_payload["patch_note_id"] = latest["patch_note_id"]
            posted = client.post("/v1/patch-note-summaries", json=summary_payload)
            _show_result("Post a summary", posted)
            if posted.status_code == 409:
                print("  already posted by an earlier run")

            # 4. List what players have posted for the game.
            _show_result(
                "Summaries for Last Epoch",
                client.get("/v1/patch-note-summaries", params={"game_id": GAME_ID}),
            )

            # 5. One error, the way a person would read it: the same summary again.
            _show_result(
                "Post the same summary again (a deliberate conflict)",
                client.post("/v1/patch-note-summaries", json=summary_payload),
            )
    except httpx.HTTPError as exc:
        print(f"Request failed before the API returned a response: {exc}")


if __name__ == "__main__":
    main()
