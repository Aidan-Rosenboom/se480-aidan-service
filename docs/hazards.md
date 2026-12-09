# Hazards: Patch Notes API

Lab 7. What a person must never lose because of this service, how it could happen, what stops it today, and what evidence says so. Replace every line in angle brackets and delete this line.

- **Written:** 12/7/2026
- **Author:** Aidan Rosenboom
- **Operations analyzed:** Patch Note Summaries and user accounts

## Losses

What a person stands to lose, from that person's side
| # | Loss |
| --- | --- |
| L1  | A person loses a patch note summary that they have written |
| L2  | A person loses credit for a summary they wrote |
| L3  | A person's real name linked to a steam id becomes public |

## Hazards

States of the system that can lead to a loss. A state, not an event and not a cause.

| # | Hazard | Leads to |
| --- | --- | --- |
| H1 | A summary being deleted by a caller who is not the author | L1 |
| H2 | A summary stored under a user_id that the poster does not control | L2 |
| H3 | A users real name and Steam ID being readable by others | L3 |
| H4 | A deleted summary cannot be recovered | L1 |

## The table

Each operation asked four questions: not provided when needed; provided when it should not be; provided too early, too late or out of order; stopped too soon or held too long. At least eight rows in all. If a question does not apply, keep the row and say why.

### POST /v1/patch-note-summaries

| # | Question | What it looks like here | Hazard | Cause | Controlled today by | Response |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Not provided when needed | a person gets a 409 because someone else posted a summary under their user id for an update  | H3,H2 | This can happen if a user enters an incorrect user_id | Nothing, but could be controlled by sessions or other forms of user auth that automatically populate the user's corerct id | control |
| 2 | Provided when it should not be | A person is provided the oportunity to post a summary under another user's ID | H2 | This can happen if a person provides another person's user_id on purpose | Nothing, future auth or sessions could force users to only use their user_id | control |
| 3 | Provided at the wrong time | The store in memory empties when the service goes down or restarts | H1 | When render restarts the current database is a store list that clears when render resets | nothing, we can add a check to prevent this for now or eventually get a local or other form of database to store the data but for now documenting the issues is the way to go for the poc | detect, and accept in writing |
| 4 | Stopped too soon | A 201 that tells a user that a summary was saved, but it is only kept in the store until the next restart | H1 | Render restarting deletes data in the store | Nothing, An actual database would be teh best way to prevent this entirely | control |

### DELETE /v1/patch-note-summaries/{summary_id}

| # | Question | What it looks like here | Hazard | Cause | Controlled today by | Response |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | Not provided when needed | Someone posted a summary under a user's `user_id` (row 1). Because only one summary is allowed per user per update, the real user gets a 409 when they try to post their own. They need the fake summary deleted, but the service can't tell which person is the real owner. | H2 | No auth, and the uniqueness rule locks the slot to whoever posted first | Nothing | control |
| 6 | Provided when it should not be | Anyone can delete any user's summary. They get its `summary_id` from the public list endpoint and send a DELETE, and the service returns 204. | H1 | DELETE takes no caller identity, and summary IDs are public through GET | Nothing | control (require the caller's identity and only allow the author to delete) |
| 7 | Provided at the wrong time | A user replacing their summary sends POST (new) and DELETE (old) close together. If the POST is handled first, it gets a 409 because the old one still exists. Then the DELETE succeeds, and the user ends up with no summary. | H4 | No update/replace endpoint, so "edit" means delete + re-post, and the uniqueness check runs before the delete has happened | Nothing | control (add a PUT/PATCH so editing doesn't need a delete), or detect (client checks the POST result before deleting) |
| 8 | Stopped too soon, or held too long | A delete takes effect immediately and permanently. If it was a mistake, whether the user's own or someone else's (row 6), the summary can't be recovered. | H4 | Hard `del` on the store, with no soft delete or grace period | Nothing | control (soft delete with a restore window) |

### Safe for whom

At least two rows that come from asking who the service assumes its user is.

| # | Who | What happens to them | Hazard | Cause | Controlled today by | Response |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | A user summarizing a game whose update names use non-English characters or spaces | They get a 422 on POST and can't post a summary for that update at all | None. They lose the ability to contribute, not a summary they already wrote, so this maps to no listed loss. | `update_version` only allows ASCII letters, digits, and `._+-` | Nothing; the 422 tells them which field failed, but they can't fix it | control (allow any Unicode up to a length limit) |
| 10 | A person with only one name | They can't register without inventing a last name, so they can't post | H3 (the service demands a real full name) | `last_name` is required with a minimum length of 1 | Nothing | control (make `last_name` optional, or use a single display name) |

### A model call, on paper

No code. If this service asked a model for something:

| # | The call | What could go wrong | Hazard | Cause | What would control it | Response |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | A user could ask a model to generate a summary for them of a games patch notes | if the user dosn't like the review and it saves as their only summary for said update and they would then have to perminently deleted to crete a new summary and the service would pay for the call | H4 | Only allowing users to store one summary and model output | Returning a models output as a draft then giving the user the opportunity to edit said draft before saving | control and document |

## Safety requirements

Three to five. Evidence that does not exist yet is written as "none yet".

| # | The service shall … | Hazard | Evidence |
| --- | --- | --- | --- |
| R1 | Never allow users to delete another user's summary | H1 | a user_id input, a user session, or some other user identification to be needed when deleting a summary |
| R2 | Never expose a user's real name or steam ID | H3 | /users exposes all users as of now, so making /users an admin only endpoint or not publically avaliable is my solution |
| R3 | offer users safe ways to delete or edit their existing summaries | H4 | users can only delete their summaries as of now but maybe adding notifications, editing options, or deletion warnings could help prevent users from accidentially deleting their entries |

## New evidence this week

`tests/test_delete_ownership.py::test_a_user_cannot_delete_another_users_summary`, for R1 (H1). One user posts a summary; a second, different user sends a DELETE for it. The test expects the delete to be refused (401 or 403) and the summary to still exist. Today the service returns 204 and the summary is gone, so the test is marked expected to fail (`xfail(strict=True)`). CI stays green while the hazard stands, and goes red the day the control lands, when the marker comes off.

## The second review

The three review questions, put to Claude opus 5.5

- **Kept.** 

Safe for whom: The table assumes the user is the person who owns the Steam account they register with, and someone who writes summaries.

The person left out: the real owner of a Steam account who hasn't signed up yet. POST /v1/users accepts any 17-digit steam_id with no proof of ownership, and rules.py allows each Steam ID to be registered only once. So someone else can register my Steam ID under my real name.

What happens to me:

My name is publicly linked to my Steam ID through GET /v1/users (L3, H3).
When I try to sign up, I get a 409 and can never register.
None of your rows cover this, and it's arguably the most serious hazard in the service.

A second group left out: people who only read summaries. They can't tell whether a summary was really written by the user it's credited to (H2).

I chose to keep this part of the AI review becasue i think it this is a very big issue that the hazards didn't address. As I continue to develop this application, I plan to move towards user authentication and removing the ability for users to get all user information through the /users endpoint.

- **Rejected.**

Evidence
Req	What would show it holds	What would show it's false	Problem with the current Evidence column
R1	The xfail test passing	The test today: 204 and the summary is gone	It describes a fix, not evidence. Point it at test_delete_ownership.py.
R2	A test that an unauthenticated GET /v1/users doesn't return names or Steam IDs	GET /v1/users today	It's false right now and has no test. Write "none yet" and say it's known false.
R3	Nothing, as written	Nothing	"Offer safe ways" can't be tested. Make it specific: "keep a deleted summary restorable for N days," or "allow editing a summary without deleting it." Then the evidence is "none yet."

I chose to reject this becasue i thought the test I cam up with was good to show that users currently can delete other user's items. I also didn't think that R2 or R3 where in scope.
- **Other**
The four questions: POST /v1/users
Your header says "Operations analyzed: Patch Note Summaries and user accounts," but there's no table for user accounts. Asking the four questions about registration:

Question	Answer
Not provided when needed	The real Steam owner gets a 409 because someone already took their ID (above).
Provided when it should not be	Registration succeeds with a Steam ID the caller doesn't own.
Wrong time	Two registrations for the same Steam ID at the same moment both succeed. You already have evidence for this: the xfail test in test_concurrency.py.
Held too long	There's no DELETE for users. A person's real name and Steam ID stay public until Render restarts, and they have no way to remove them (L3).