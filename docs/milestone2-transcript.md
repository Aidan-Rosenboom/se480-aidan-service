# Milestone 2 demo: transcript

The words spoken in the demo video, with what is on screen in bold. Everything shown is the deployed service at https://se480-aidan-service.onrender.com, except the failure reproduction in part 4, which runs locally against a fake Steam.

## 1. The pitch (0:00 to 0:20)

**On screen: `/docs` on the deployed URL.**

This is the Patch Notes API. When a game ships a big update, a player wants to know what changed. This service fetches the game's major-update patch notes straight from Steam, and lets players post short summaries of them for each other.

## 2. The main journey (0:20 to 1:20)

**On screen: a terminal, running `python client/example.py https://se480-aidan-service.onrender.com`.**

This is the sample client, walking the main journey against the deployed service. First it registers a player, and gets a 201. Then it asks for Last Epoch's patch notes. The service calls Steam, and comes back with the major updates, newest first: here, the 1.5 patch overview. Next, the player posts a summary of that patch, linked to Steam's patch note id, and gets another 201. Listing the summaries for Last Epoch now shows it. Every step prints an X-Request-ID; I'll come back to that.

## 3. One error, the way a person reads it (1:20 to 1:40)

**On screen: the client's last step, the 409.**

The last step posts the same summary again. The service says no, with a 409 Conflict, in plain words: a summary for this user, game and update already exists. And conflicts_with says exactly which values clashed, so the person knows what to change.

## 4. The failure that matters (1:40 to 2:20)

**On screen: the output of `python scripts/reproduce_steam_failure.py`, then `docs/postmortem.md`.**

My proposal named the Steam call as the riskiest operation, and Lab 5 found how it fails. This script points the service at a fake Steam. First, a healthy answer, for comparison. Then Steam answers with the wrong game: a player who asked for Last Epoch gets Dota 2's patch notes, with a 200. The log says INFO, and the metrics count it as a success. Nothing notices. Compare the last case, Steam down: that one is loud, a 503, a warning in the log, and the unavailable counter moves. The postmortem covers why, and the fix, checking the game id in every answer, is planned for the final.

## 5. What the service says about itself (2:20 to 3:00)

**On screen: `/health`, then `/metrics`, then one line in Render's Logs.**

Health reports when this process started, which commit is deployed, and how many users and summaries it holds: counts, never contents. Metrics counts requests by route template and status class, and Steam calls by outcome. And in Render's logs, here is one request: one JSON line, with its request id, the route as a template, never the raw path, its status, and how long it took. That is the same id the client printed, so one search finds the whole story. Thanks for watching.
