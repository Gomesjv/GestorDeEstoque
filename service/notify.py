import os
import logging
import requests
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)


class Notify:
    def __init__(self):
        # Full webhook URL can be overridden via env var WEBHOOK_URL
        self.__url = os.getenv(
            "WEBHOOK_URL", "http://localhost:8001/api/v1/webhook/order"
        )

    def send_event(self, data):
        try:
            response = requests.post(url=self.__url, json=data, timeout=5)
            response.raise_for_status()
            return response.text
        except RequestException as exc:
            logger.error("Falha ao enviar evento para webhook %s: %s", self.__url, exc)
            return None

