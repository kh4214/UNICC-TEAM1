"""Launch a temporary Chromium context and verify its public exit country only."""
import argparse
import json
from pathlib import Path

from agent.browser_verifier import BrowserGeoLocationVerifier
from agent.session_manager import launch_local_browser
from agent.vpn_checker import VPNVerificationError, normalize_country

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="Fail-closed browser public exit-country verifier")
    parser.add_argument("--country", required=True, help="KE/Kenya, NG/Nigeria, or SL/Sierra Leone")
    parser.add_argument("--vpn-service-config", type=Path, default=ROOT / "config" / "vpn_geolocation.json")
    args = parser.parse_args()
    try:
        country = normalize_country(args.country)
        config = json.loads(args.vpn_service_config.read_text(encoding="utf-8"))
        verifier = BrowserGeoLocationVerifier(config["endpoint"], country_field=config.get("country_field", "country_name"), timeout_ms=config.get("timeout_seconds", 10) * 1000)
        with launch_local_browser(geolocation_endpoint=verifier.endpoint) as sessions:
            with sessions.fresh_session("browser-vpn-validation") as page:
                verification = verifier.verify(page, country)
    except (OSError, ValueError, json.JSONDecodeError, VPNVerificationError, RuntimeError) as exc:
        parser.exit(1, f"Browser VPN verification failed: {exc}\n")
    print(f"Verified browser public VPN exit country: {verification.observed_country} ({verification.service_endpoint})")


if __name__ == "__main__":
    main()
