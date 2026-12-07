# us-weather-alerts

A tiny Git scraper for active U.S. weather alerts from the National Weather
Service API. Each run stores a normalized snapshot in `data/latest.json`;
Git history records changes over time.

Run locally with `python scrape.py`. Run tests with
`python -m unittest discover -s tests -v`. GitHub Actions refreshes the
snapshot every six hours and can also be started manually.

Source: [NWS API](https://api.weather.gov/alerts/active). The scraper keeps
the 100 most recently sent alerts and does not include full alert descriptions.
