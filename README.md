# Sports App

A cross-platform football tracker for NFL and FBS college fans. Follow up to 5 teams and see their games and standings in one place.

Built for Intro to Software Engineering by Howard Miller, Avery Reynolds, Sunay Kanade and Ryan Anteen.

## Features
- Sign up, sign in and sign out (Supabase Auth); only signed-in users can reach app pages
- Two roles: **member** and **admin** (admins can list users, change roles and delete users)
- Follow and unfollow up to 5 NFL or FBS teams (the limit is enforced in the database)
- Followed-games view, upcoming-games query and daily standings
- General chat room for all signed-in users (delete your own messages; admins can delete any)
- About 168 teams loaded from ESPN with logos, colors and conferences

## Tech stack
| Part | Technology |
| --- | --- |
| Client | Python 3.10+, [Flet](https://flet.dev) (desktop, web, mobile) |
| Backend | [Supabase](https://supabase.com) (PostgreSQL, Auth, Row Level Security) |
| Data source | ESPN public API (no key needed) |
| Scheduling | GitHub Actions, daily at 10:00 UTC |
| Tooling | [uv](https://docs.astral.sh/uv/), pytest |

## Setup
1. Clone the repo:
   ```bash
   git clone https://github.com/spartan231/Sports-App.git
   cd Sports-App
   ```
2. Copy `.env.example` to `.env` and fill in `SUPABASE_URL`, `SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_ROLE_KEY`. They're under Supabase → Project Settings → API.
3. In the Supabase SQL editor, run the files in `supabase/migrations/` in this order:
   `init_schema.sql` → `user-favorites.sql` → `favorites-cap.sql` → `followed-games.sql` → `standings.sql` → `admin-rls.sql` → `chat.sql` → `followed-games-own.sql`
4. Load the data:
   ```bash
   uv run supabase/scripts/populate_teams.py
   uv run supabase/scripts/fetch_standings.py
   uv run supabase/scripts/poll_scores.py
   ```
5. Run the app from `flet-app/`:
   ```bash
   uv run flet run          # desktop
   uv run flet run --web    # browser
   ```
6. Sign up in the app, then make yourself an admin in the SQL editor:
   ```sql
   update public.profiles set role = 'admin' where username = '<your username>';
   ```
   Sign out and back in to see the **Users** button. The app checks your role once per sign-in.
7. Run the tests from `flet-app/` (they don't need Supabase):
   ```bash
   uv run pytest
   ```

### Daily standings refresh
To turn on the daily refresh, add `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` as repository secrets (Settings → Secrets and variables → Actions). The **Daily standings** workflow then runs every day, and you can also start it by hand from the Actions tab.

### Live scores
The **Live scores** workflow uses the same two secrets. Every 10 minutes it runs `poll_scores.py`, which copies the current week's NFL and FBS games and scores from ESPN into `cached_games`. GitHub can start scheduled runs a few minutes late, so scores may lag by about 10–15 minutes.
