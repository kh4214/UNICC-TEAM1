"""Standalone public VPN exit-country verification; never prints the public IP."""
import argparse
import json
from pathlib import Path

from agent.vpn_checker import GeoLocationVerifier, VPNVerificationError, normalize_country

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="Fail-closed public VPN exit-country verifier")
    parser.add_argument("--country", required=True, help="KE/Kenya, NG/Nigeria, or SL/Sierra Leone")
    parser.add_argument("--vpn-service-config", type=Path, default=ROOT / "config" / "vpn_geolocation.json")
    args = parser.parse_args()
    try:
        country = normalize_country(args.country)
        config = json.loads(args.vpn_service_config.read_text(encoding="utf-8"))
        verification = GeoLocationVerifier(**config).verify(country)
    except (OSError, ValueError, json.JSONDecodeError, VPNVerificationError) as exc:
        parser.exit(1, f"VPN verification failed: {exc}\n")
    print(f"Verified public VPN exit country: {verification.observed_country} ({verification.service_endpoint})")


if __name__ == "__main__":
    main()
