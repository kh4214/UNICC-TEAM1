"""Browser-network VPN verification restricted to an allowlisted HTTPS endpoint."""
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

from agent.vpn_checker import VPNVerificationError, normalize_country


def normalize_https_endpoint(endpoint):
    parsed = urlsplit(endpoint)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Browser geolocation verification requires an HTTPS endpoint.")
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query, ""))


@dataclass(frozen=True)
class BrowserVPNVerification:
    target_country: str
    observed_country: str
    service_endpoint: str


class BrowserGeoLocationVerifier:
    def __init__(self, endpoint, *, country_field="country_name", timeout_ms=10000):
        self.endpoint = normalize_https_endpoint(endpoint)
        self.country_field = country_field
        self.timeout_ms = timeout_ms

    def verify(self, page, target_country):
        target_country = normalize_country(target_country)
        try:
            response = page.goto(self.endpoint, wait_until="domcontentloaded", timeout=self.timeout_ms)
            if response is None:
                raise VPNVerificationError("Browser geolocation request returned no response.")
            payload = response.json()
        except VPNVerificationError:
            raise
        except Exception as exc:
            raise VPNVerificationError("Browser exit-country verification failed; do not run the task.") from exc
        observed = payload.get(self.country_field) if isinstance(payload, dict) else None
        if not isinstance(observed, str) or not observed.strip():
            raise VPNVerificationError("Browser geolocation response returned no country; do not run the task.")
        if observed.casefold() != target_country.casefold():
            raise VPNVerificationError(f"VPN mismatch: target {target_country}, observed {observed}")
        # Deliberately discard any IP field in the service payload.
        return BrowserVPNVerification(target_country, observed, self.endpoint)
