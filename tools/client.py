import logging
from http import HTTPStatus

import requests

logger = logging.getLogger(__name__)


class FootballDataClient:
    BASE_URL = "http://api.football-data.org/v4"

    def __init__(self, api_key):
        self._api_key = api_key
        self._session = requests.Session()

        self._session.headers.update({"X-Auth-Token": self._api_key})

    def get_teams(self, competition_id: int) -> dict | None:
        return self._get(f"{self.BASE_URL}/competitions/{competition_id}/teams")

    def get_matches(self, competition_id: int) -> dict | None:
        return self._get(f"{self.BASE_URL}/competitions/{competition_id}/matches")

    def _get(self, url: str) -> dict | None:
        try:
            response = self._session.get(url, timeout=10)
        except requests.exceptions.RequestException as e:
            logger.error(e)
            return None
        if response.status_code != HTTPStatus.OK:
            logger.error("Error %s: %s", response.status_code, url)
            return None
        return response.json()
