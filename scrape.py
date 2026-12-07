#!/usr/bin/env python3
"""Snapshot active U.S. weather alerts from the National Weather Service."""

import json
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen


SOURCE = "https://api.weather.gov/alerts/active"
USER_AGENT = "us-weather-alerts/1.0 (https://github.com/vanmassey/us-weather-alerts)"
OUTPUT = Path(__file__).parent / "data" / "latest.json"


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/geo+json", "User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=30) as response:
            data = response.read(20 * 1024 * 1024 + 1)
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"could not fetch {url}: {exc}") from exc
    if len(data) > 20 * 1024 * 1024:
        raise ValueError("response exceeds 20 MiB")
    return json.loads(data)


def normalize(payload):
    features = payload.get("features")
    if not isinstance(features, list):
        raise ValueError("NWS response has no features list")

    alerts = []
    for feature in features:
        properties = feature.get("properties") or {}
        alert_id = properties.get("id") or feature.get("id")
        if not alert_id:
            continue
        alerts.append(
            {
                "id": alert_id,
                "sent": properties.get("sent"),
                "effective": properties.get("effective"),
                "expires": properties.get("expires"),
                "event": properties.get("event"),
                "severity": properties.get("severity"),
                "headline": properties.get("headline"),
                "area": properties.get("areaDesc"),
                "url": properties.get("@id") or feature.get("id"),
            }
        )
    alerts.sort(key=lambda alert: (alert["sent"] or "", alert["id"]), reverse=True)
    return {"source": SOURCE, "alerts": alerts[:100]}


def main():
    try:
        snapshot = normalize(fetch_json(SOURCE))
        OUTPUT.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"us-weather-alerts: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {len(snapshot['alerts'])} alerts to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
