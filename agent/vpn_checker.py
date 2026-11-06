"""Independent VPN exit-country verification through a configured IP service."""
import json
from dataclasses import dataclass
from urllib.request import Request, urlopen

COUNTRY_CODES = {"KE": "Kenya", "NG": "Nigeria", "SL": "Sierra Leone"}
VALID = set(COUNTRY_CODES.values())


class VPNVerificationError(RuntimeError):
    pass


@dataclass(frozen=True)
class VPNVerification:
    target_country: str
    observed_country: str
    service_endpoint: str


def normalize_country(value):
    cleaned = value.strip()
    if cleaned.upper() in COUNTRY_CODES:
        return COUNTRY_CODES[cleaned.upper()]
    for country in VALID:
        if cleaned.casefold() == country.casefold():
            return country
    raise ValueError("Supported countries are KE/Kenya, NG/Nigeria, and SL/Sierra Leone.")


class GeoLocationVerifier:
    def __init__(self, endpoint, *, country_field="country_name", timeout_seconds=10, opener=urlopen):
        if not endpoint.startswith("https://"):
            raise ValueError("A legitimate HTTPS geolocation endpoint is required.")
        self.endpoint = endpoint
        self.country_field = country_field
        self.timeout_seconds = timeout_seconds
        self.opener = opener

    def verify(self, target_country):
        target_country = normalize_country(target_country)
        request = Request(self.endpoint, headers={"Accept": "application/json", "User-Agent": "UNICC-Testing-Agent/Phase1"})
        try:
            with self.opener(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise VPNVerificationError("Could not verify VPN exit country; do not run the task.") from exc
        observed = payload.get(self.country_field)
        if not isinstance(observed, str) or not observed.strip():
            raise VPNVerificationError("Geolocation service returned no country; do not run the task.")
        if observed.casefold() != target_country.casefold():
            raise VPNVerificationError(f"VPN mismatch: target {target_country}, observed {observed}")
        # The service may return an IP address, but this tool deliberately never
        # returns, prints, or persists it.
        return VPNVerification(target_country, observed, self.endpoint)


def check(country, observed_country, evidence):
    """Compatibility helper for legacy tests; not used by the command-line runner."""
    if country not in VALID or not observed_country or not evidence:
        raise ValueError("Supply a supported country and verification evidence.")
    if observed_country != country:
        raise ValueError(f"VPN mismatch: target {country}, observed {observed_country}")
    return True
