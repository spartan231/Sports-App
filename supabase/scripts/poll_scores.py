# /// script
# dependencies = [
#   "httpx",
#   "python-dotenv",
#   "supabase",
# ]
# ///
"""Poll ESPN scoreboards and upsert the current week's games into public.cached_games.

Opponents not in public.teams yet (e.g. FCS teams) are added with followable = false,
so they show up in scores but not in team search.
Run from the repo root: uv run supabase/scripts/poll_scores.py
"""

import os
from datetime import datetime, timezone

from dotenv import load_dotenv, find_dotenv
from supabase import create_client

import espn

SCOREBOARDS = {
    "nfl": {},
    # groups=80 is FBS; this also returns FBS-vs-FCS games
    "college-football": {"groups": 80, "limit": 1000},
}


def new_team_row(league, team, now):
    return {
        "league": league,
        "espn_id": team["id"],
        "abbreviation": team.get("abbreviation"),
        "display_name": team["displayName"],
        "short_name": team.get("shortDisplayName"),
        "location": team.get("location"),
        "nickname": team.get("name"),
        "color": team.get("color"),
        "logo_url": team.get("logo"),
        "followable": False,
        "updated_at": now,
    }


def to_row(league, event, ids, now):
    sides = {c["homeAway"]: c for c in event["competitions"][0]["competitors"]}
    status = event["status"]["type"]
    state = status["state"]  # 'pre', 'in' or 'post', same as our check constraint

    def score(side):
        # ESPN reports 0-0 before kickoff; store null so "no score yet" is clear
        return None if state == "pre" else int(sides[side].get("score") or 0)

    return {
        "league": league,
        "espn_event_id": event["id"],
        "season": event["season"]["year"],
        "week": event.get("week", {}).get("number"),
        "start_time": event["date"],
        "state": state,
        "status_detail": status.get("shortDetail"),
        "home_team_id": ids[(league, sides["home"]["team"]["id"])],
        "away_team_id": ids[(league, sides["away"]["team"]["id"])],
        "home_score": score("home"),
        "away_score": score("away"),
        "updated_at": now,
    }


def has_real_teams(event):
    """Skip games whose opponent isn't decided yet (ESPN uses placeholder ids for TBD)."""
    return all(not c["team"]["id"].startswith("-") for c in event["competitions"][0]["competitors"])


def main():
    load_dotenv(find_dotenv())
    supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
    now = datetime.now(timezone.utc).isoformat()

    # Fetch everything before writing anything
    events = [
        (league, event)
        for league, params in SCOREBOARDS.items()
        for event in espn.get(f"/site/v2/sports/football/{league}/scoreboard", params)["events"]
        if has_real_teams(event)
    ]

    teams = supabase.table("teams").select("id, league, espn_id").execute().data
    ids = {(t["league"], t["espn_id"]): t["id"] for t in teams}

    # Collect unknown opponents in a dict so a team playing twice is only inserted once
    unknown = {}
    for league, event in events:
        for c in event["competitions"][0]["competitors"]:
            key = (league, c["team"]["id"])
            if key not in ids:
                unknown[key] = new_team_row(league, c["team"], now)
    if unknown:
        added = supabase.table("teams").insert(list(unknown.values())).execute().data
        ids.update({(t["league"], t["espn_id"]): t["id"] for t in added})
        print(f"Added {len(added)} non-followable teams")

    rows = [to_row(league, event, ids, now) for league, event in events]
    if rows:
        supabase.table("cached_games").upsert(rows, on_conflict="league,espn_event_id").execute()
    print(f"Upserted {len(rows)} games")


if __name__ == "__main__":
    main()
