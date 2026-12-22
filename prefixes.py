#!/usr/bin/env python3
"""Fetch announced IPv4/IPv6 prefixes for one or more ASNs from RIPEstat."""

import argparse
from pathlib import Path
import requests
import urllib3

# Suppress SSL warning when using verify=False to bypass Zscaler certificate issues
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def parse_asn_token(raw: str) -> str:
    """Normalize an ASN token by stripping whitespace, comments, and optional AS prefix."""
    token = raw.split("#", 1)[0].strip()
    if token.upper().startswith("AS"):
        token = token[2:].strip()
    return token


def load_asns_from_file(path: Path) -> list[str]:
    """Read ASNs from a file (one per line and/or comma-separated, ignoring blanks/comments)."""
    asns: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        cleaned = line.split("#", 1)[0].strip()
        if not cleaned:
            continue
        for part in cleaned.split(","):
            token = parse_asn_token(part)
            if token:
                asns.append(token)
    return asns


def get_prefixes_for_asn(asn_num: str) -> list[dict]:
    """Query RIPEstat for announced prefixes belonging to AS<asn_num>."""
    url = f"https://stat.ripe.net/data/announced-prefixes/data.json?resource=AS{asn_num}"
    # verify=False bypasses SSL inspection errors when Python lacks the Zscaler root CA
    response = requests.get(url, verify=False)
    if response.status_code == 200:
        data_dict = response.json()
        return data_dict.get("data", {}).get("prefixes", [])
    print(f"Failed to fetch data for {asn_num}. Status code: {response.status_code}")
    return []


def write_prefixes_file(asn_num: str, prefixes: list[dict]) -> None:
    """Write announced prefixes for a single ASN to AS<asn_num>.txt."""
    with open(f"AS{asn_num}.txt", "w", encoding="utf-8") as file:
        for item in prefixes:
            file.write(f"{item['prefix']}\n")


def main() -> None:
    """Parse CLI arguments and fetch prefixes for a single ASN, list, or input file."""
    parser = argparse.ArgumentParser(
        description="Query RIPEstat and obtain a list of announced prefixes for a given ASN"
    )
    parser.add_argument(
        "-a", "--asn", type=str, help="The ASN you want to query excluding AS, i.e. 1234"
    )
    parser.add_argument(
        "-l", "--list", help='A comma separated list of ASNs to query, i.e. "1234,5678,8901"'
    )
    parser.add_argument(
        "-i", "--input-file", type=Path, help="Path to a file containing ASNs to query"
    )
    parser.add_argument(
        "-f",
        "--file",
        help="Optional: Output ASNs to a file, will be a text named after the ASN",
        action="store_true",
    )
    args = parser.parse_args()

    targets: list[str] = []
    if args.asn:
        token = parse_asn_token(args.asn)
        if token:
            targets.append(token)
    elif args.list:
        for part in args.list.split(","):
            token = parse_asn_token(part)
            if token:
                targets.append(token)
    elif args.input_file:
        if not args.input_file.is_file():
            print(f"Input file not found: {args.input_file}")
            return
        targets = load_asns_from_file(args.input_file)
    else:
        print("Please provide a valid argument, --help for help.")
        return

    for asn_num in targets:
        prefixes = get_prefixes_for_asn(asn_num)
        print(f"Announced prefixes for ASN: AS{asn_num}")
        for item in prefixes:
            print(item["prefix"])
        print()
        if args.file:
            write_prefixes_file(asn_num, prefixes)


if __name__ == "__main__":
    main()