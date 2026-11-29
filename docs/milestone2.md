# Milestone 2 status: Patch Notes API

- **Deployed:** https://se480-aidan-service.onrender.com (API docs at [/docs](https://se480-aidan-service.onrender.com/docs))
- **Demo video:** <link, and passcode if it has one>. Transcript: [milestone2-transcript.md](milestone2-transcript.md)

## What shipped against the proposal

The proposal's Milestone 2 scope was everything in `openapi.yaml`, and all of it is running on Render:

- All eight v1 operations: users (list, register, get one), patch-note summaries (list by game, post, get one, delete), and Steam patch notes for a game, matching the contract, with problem-details errors (400, 404, 405, 409, 500, 503).
- pytest, Schemathesis (inside the contract test), OpenAPI lint and the deployed smoke check run in CI.
- `/docs`, `/openapi.json`, the README and the sample client work. The client now walks the whole main journey against the deployed URL.
- Steam retrieval and summary conflicts return the documented error shapes: a 503 when Steam does not answer, a 409 for a duplicate summary.
- Lab 5, which the proposal had planned for the final: request ids and one JSON log line per request, `/health` with start time, commit and counts, `/metrics`, an SLO measured on the deployed service ([slo.md](slo.md)), two deliberate breaks, and a postmortem ([postmortem.md](postmortem.md)).

## What did not ship, and why

- **Authentication and sessions.** Deferred to v2 since Lab 3, as the proposal's What changed section says, to keep security risk and scope down.
- **Durable storage, Steam retries and caching, and data-quality checks.** These were always planned for the final, not this milestone. The store is still in memory, so a restart empties it, and `/health` shows that happening.
- **A fix for the failure that matters.** Lab 5 reproduced it, but did not fix it: when Steam answers with another game's posts, the service passes them on as a 200 and counts them as success.

## Next, for the final (Dec 4)

1. Check every Steam event's `appid` against the game requested, count refused answers as `steam_requests_total{outcome="wrong_game"}`, and take the expected-failure marker off `tests/test_steam_failure.py`.
2. Replace the in-memory store with durable storage, and decide how the duplicate Steam ID check and the write become one step (`tests/test_concurrency.py`).
3. Add Steam retries and caching, so the last good answer can be served when Steam is down: the SLO's budget-spent plan.
