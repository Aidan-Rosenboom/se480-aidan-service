"""A known hazard, reproduced on demand: one user deletes another user's summary.

Hazard H1 in docs/hazards.md, requirement R1. DELETE /v1/patch-note-summaries/{summary_id}
takes only the summary's id and never asks who is calling. Summary ids are not
secret: GET /v1/patch-note-summaries lists every one. So any caller can delete
any summary.

The service has no way yet to say who a caller is. Here the second user names
themselves in an X-User-Id header, standing in for whatever the fix adopts
(a session, a bearer token). Today that header is ignored and the delete goes
through.

The test is marked as an expected failure, strictly: CI stays green while the
hazard stands, and goes red the day the test passes. That day the marker comes
off, and this file becomes the proof that R1 holds.
"""

import pytest

AUTHOR = {"first_name": "Aidan", "last_name": "Rosenboom", "steam_id": "76561198012345678"}
OTHER = {"first_name": "Sam", "last_name": "Rivera", "steam_id": "76561198000000001"}

KNOWN_HAZARD = (
    "Known hazard H1: DELETE takes no caller identity, so any user can delete any "
    "summary. R1 has no control yet."
)


@pytest.mark.xfail(strict=True, reason=KNOWN_HAZARD)
def test_a_user_cannot_delete_another_users_summary(client):
    author = client.post("/v1/users", json=AUTHOR).json()
    other = client.post("/v1/users", json=OTHER).json()
    summary = client.post(
        "/v1/patch-note-summaries",
        json={
            "user_id": author["user_id"],
            "game_id": "10",
            "text_content": "Balance changes",
            "update_version": "1.4.0",
        },
    ).json()
    summary_id = summary["summary_id"]

    response = client.delete(
        f"/v1/patch-note-summaries/{summary_id}",
        headers={"X-User-Id": other["user_id"]},
    )

    assert response.status_code in (401, 403)
    still_there = client.get(f"/v1/patch-note-summaries/{summary_id}?game_id=10")
    assert still_there.status_code == 200
