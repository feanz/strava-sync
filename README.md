# strava-sync

Downloads your latest Strava cycling ride as a TCX file and opens Garmin Connect so you can import it in one click.

## How it works

1. Fetches your most recent cycling activity from Strava via the API
2. Downloads the activity streams (GPS, heart rate, cadence, power)
3. Converts them to a TCX file
4. Opens the Garmin Connect import page in your browser
5. You drag and drop (or browse to) the TCX file to complete the import

## Prerequisites

- Python 3.10 or later
- A Strava account with at least one cycling activity

## Installation

```bash
git clone <repo-url>
cd strava-sync
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

## Strava API Setup

You need to register a free Strava API application to get credentials.

1. Go to **https://www.strava.com/settings/api** (you must be logged in)
2. Fill in the form:
   - **Application Name**: anything (e.g. `My Garmin Sync`)
   - **Category**: Other
   - **Website**: `http://localhost`
   - **Authorization Callback Domain**: `localhost`
3. Click **Save** — copy your **Client ID** and **Client Secret**
4. Add them to your `.env` file:

```dotenv
STRAVA_CLIENT_ID=your_client_id_here
STRAVA_CLIENT_SECRET=your_client_secret_here
```

## Usage

```bash
python sync.py
```

On first run, your browser opens automatically for Strava authorisation — click **Authorize**, then return to the terminal.

The script will:
- Show your latest ride details and ask for confirmation
- Download the activity data and build a TCX file in the current directory
- Open **connect.garmin.com/modern/import-data** in your browser

On the Garmin Connect import page, drag the TCX file onto the page or click **Import Data** and select it.

## Options

```bash
# Skip the confirmation prompt
python sync.py --yes

# Also include indoor/virtual rides (Zwift, MyWhoosh, etc.)
python sync.py --include-virtual

# Save the TCX file to a specific location
python sync.py --tcx-out ~/Desktop/my_ride.tcx
```

## Troubleshooting

**No activities found**
If your rides are recorded as indoor/virtual, use `--include-virtual`.

**Strava re-authentication needed**
Delete the three token lines from `.env` and re-run:
```dotenv
STRAVA_ACCESS_TOKEN=
STRAVA_REFRESH_TOKEN=
STRAVA_TOKEN_EXPIRES_AT=
```

**Port 8765 already in use during Strava auth**
Change `STRAVA_REDIRECT_PORT` in `.env` to another unused port (e.g. `8766`).
