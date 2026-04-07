#!/usr/bin/env python3
import argparse
import os
import sys
import webbrowser

import env_utils
import strava_auth
import strava_client
import tcx_builder

GARMIN_IMPORT_URL = "https://connect.garmin.com/modern/import-data"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Download your latest Strava cycling ride as a TCX file and open Garmin Connect for upload."
    )
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Skip the confirmation prompt.",
    )
    parser.add_argument(
        "--include-virtual",
        action="store_true",
        help="Also consider VirtualRide activities (e.g. Zwift).",
    )
    parser.add_argument(
        "--tcx-out",
        metavar="PATH",
        help="Save the TCX file to a specific path (default: current directory).",
    )
    return parser.parse_args()


def validate_env():
    required = ["STRAVA_CLIENT_ID", "STRAVA_CLIENT_SECRET"]
    missing = [k for k in required if not env_utils.get(k)]
    if missing:
        print("ERROR: The following variables are missing from your .env file:")
        for k in missing:
            print(f"  {k}")
        print("\nCopy .env.example to .env and fill in the required values.")
        sys.exit(1)


def format_distance(metres) -> str:
    if metres is None:
        return "unknown distance"
    km = float(metres) / 1000
    return f"{km:.1f} km"


def main():
    args = parse_args()

    env_utils.load()
    validate_env()

    # --- Strava auth ---
    try:
        access_token = strava_auth.get_valid_token()
    except Exception as exc:
        print(f"ERROR: Strava authentication failed: {exc}")
        sys.exit(1)

    # --- Fetch latest ride ---
    print("Fetching latest Strava cycling activity...")
    activity = strava_client.get_latest_ride(
        access_token,
        include_virtual=args.include_virtual,
    )

    if activity is None:
        sport_hint = " (including VirtualRide)" if args.include_virtual else ""
        print(f"No cycling activities found on your Strava profile{sport_hint}.")
        sys.exit(0)

    start_date = activity.get("start_date_local") or activity.get("start_date", "")
    dist_str = format_distance(activity.get("distance"))
    print(f"\n  Activity : {activity['name']}")
    print(f"  Date     : {start_date}")
    print(f"  Distance : {dist_str}")
    print(f"  ID       : {activity['id']}\n")

    # --- Confirm ---
    if not args.yes:
        try:
            answer = input("Download this activity as TCX? [Y/n] ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\nAborted.")
            sys.exit(0)
        if answer and answer not in ("y", "yes"):
            print("Aborted.")
            sys.exit(0)

    # --- Download streams ---
    print("Downloading activity streams from Strava...")
    try:
        streams = strava_client.get_streams(access_token, activity["id"])
    except Exception as exc:
        print(f"ERROR: Failed to fetch activity streams: {exc}")
        sys.exit(1)

    stream_summary = ", ".join(streams.keys()) if streams else "none"
    print(f"  Streams  : {stream_summary}")

    # --- Build TCX ---
    if args.tcx_out:
        tcx_path = args.tcx_out
    else:
        tcx_path = os.path.join(os.getcwd(), f"strava_{activity['id']}.tcx")

    print("Building TCX file...")
    try:
        tcx_builder.build_tcx(activity, streams, tcx_path)
    except Exception as exc:
        print(f"ERROR: Failed to build TCX file: {exc}")
        sys.exit(1)

    # --- Open Garmin Connect ---
    abs_path = os.path.abspath(tcx_path)
    print(f"\nTCX file saved to:\n  {abs_path}\n")
    print("Opening Garmin Connect import page in your browser...")
    webbrowser.open(GARMIN_IMPORT_URL)
    print("\nDrag and drop the file onto the Garmin Connect import page, or click 'Import Data' and select it.")


if __name__ == "__main__":
    main()
