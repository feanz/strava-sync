import requests

API_BASE = "https://www.strava.com/api/v3"

STREAM_TYPES = [
    "time",
    "latlng",
    "distance",
    "altitude",
    "heartrate",
    "watts",
    "cadence",
    "velocity_smooth",
]

CYCLING_SPORT_TYPES = {"Ride", "VirtualRide", "EBikeRide", "MountainBikeRide"}


def get_latest_ride(access_token: str, include_virtual: bool = False) -> dict | None:
    resp = requests.get(
        f"{API_BASE}/athlete/activities",
        headers={"Authorization": f"Bearer {access_token}"},
        params={"per_page": 20},
    )
    resp.raise_for_status()
    sport_types = CYCLING_SPORT_TYPES if include_virtual else CYCLING_SPORT_TYPES - {"VirtualRide"}
    for activity in resp.json():
        if activity["sport_type"] in sport_types:
            return activity
    return None


def get_streams(access_token: str, activity_id: int) -> dict:
    resp = requests.get(
        f"{API_BASE}/activities/{activity_id}/streams",
        headers={"Authorization": f"Bearer {access_token}"},
        params={"keys": ",".join(STREAM_TYPES), "key_by_type": "true"},
    )
    resp.raise_for_status()
    data = resp.json()
    return {k: v["data"] for k, v in data.items() if "data" in v}
