# Final report: Patch notes API

About two pages, grown from `docs/milestone2.md`. Replace every line in angle brackets and delete this line.

- **Deployed at:** https://se480-aidan-service.onrender.com/
- **Submitted commit:** Lab 7: Final Commit
- **Written:** 12/08/2026

## What it is, and who it is for

This service is for users who want to read about the newest updates to their favorite games and write summaries about them. It does this by extracting Steam store page patch note summaries that users can then write summaries about. The users for this service are people who would like to either call the steam store page directly or create summaries for different game patch notes and be able to retrieve these items via an api that could integrate a frontend of some sort.


## What shipped against the proposal, and what did not

Shipped:

- Steam store page providing patch note information about a given game, the create users endpoint that allowed users to create profiles, and the patch note summaries section that allows users to create and submit patch note summaries. You can see this working from our deployed site on render at https://se480-aidan-service.onrender.com/docs 

Did not ship:

- User authentication and Database storage. I had looked into setting up user authentication and a database to store these summaries but I just didn't have time to complete this so I posponed these items into V2 of this project.

## How it is built and run

The contract is [openapi.yaml](../openapi.yaml): it lists every route, field and status code the service answers with, and the problem-details body each error returns. CI holds the code to it on every push: `tests/test_contract.py` uses Schemathesis to generate requests from the spec and check each response against it, and confirms that the paths the app serves are the paths the spec lists, while Redocly lints the spec itself. In operation, the [SLO](slo.md) promises that over any 7 days, 99% of requests to read a game's Steam patch notes or its summaries get a non-5xx answer in under 2.5 seconds. Measured once on Nov 27, it held at exactly 99.0% for speed, with all three slow requests waiting on Steam. The failure that mattered, in the [postmortem](postmortem.md), is one that neither the contract nor the SLO can see: when Steam's feed answered with another game's events, the service served Dota 2's patch notes as Last Epoch's, with a 200 that matched the spec and counted as a good event. The fix, comparing each event's `appid` with the game requested, has not landed yet. Until it does, the failure is held as a strict expected-failure test in `tests/test_steam_failure.py`, so CI will flag the day it is fixed.

## What comes next

-  The next piece of work is planning for ways to combat the user authentication to try and resolve hazards H1, H2, and H3. User authentication or some form of sessions I believe would help prevent summaries being deleted by callers who are not the author by only giving a signed in user the ability to delete their own summaries. User authentication would also hide away the risk of exposing someones real name and steam ID publically via the /users endpoint, this endpoint I believe should become and admin only endpoint or avaliable to no one.

## The fresh-clone check

Run alone, in a fresh Codespace, following the README and nothing else.

- **What worked:** Make test and Make check commands worked, the readme's instructions on how to run the service also worked as expected
- **What had to be guessed:** All of the commands in the make file wern't listed
- **What failed:** Nothing had failed for me through setting up the new codespace and walking through my readme to get my service started and check my tests
- **The fix made:** listed reference to the other make file commands and updated AI tools used

## Safety case fragment

For the hazzard H1, a summary being deleted by a caller who is not the author. I chose this hazard becasue it was the one that showed up the most in my hazards.md file and it has a very large impact if users are allowed to delete other user's summaries.

- **Claim.** As of now this service can't garentee that your patch note summaries are safe.
- **Argument.** The claim should be believed becasue we have no user authentication in place or any standards around deleting a summary that require a user_id or a user session to access the delete endpoint
- **Evidence.** Users can see this for themselves with the test_delete_ownership.py test that shows this exact senario
- **What would make it false.** This claim would become false if we implemented user authentication that allowed users to sign into sessions or barred users from accessing delete without providing their user id and a session that was attached to said user id.