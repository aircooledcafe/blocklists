#!/usr/bin/env python3
"""Split mixed IPv4/IPv6 CIDR and IP list files into separate v4 and v6 files."""

import argparse
import ipaddress
import sys
from pathlib import Path


def parse_network(raw: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network | None:
    """Strip comments/whitespace and parse a line as an IPv4 or IPv6 network."""
    line = raw.split("#", 1)[0].strip()
    if not line:
        return None
    # strict=False converts host IPs like 1.2.3.4 into 1.2.3.4/32
    return ipaddress.ip_network(line, strict=False)


def format_networks(
    nets: list[ipaddress.IPv4Network | ipaddress.IPv6Network],
    *,
    aggregate: bool,
) -> list[str]:
    """Deduplicate, sort, and optionally collapse/merge networks into strings."""
    if not nets:
        return []
    if aggregate:
        return [str(net) for net in ipaddress.collapse_addresses(nets)]
    return [str(net) for net in sorted(set(nets))]


def collect_networks(
    src: Path,
) -> tuple[list[ipaddress.IPv4Network], list[ipaddress.IPv6Network], int]:
    """Parse a single input file into IPv4 networks, IPv6 networks, and invalid count."""
    v4_nets: list[ipaddress.IPv4Network] = []
    v6_nets: list[ipaddress.IPv6Network] = []
    invalid_count = 0

    for lineno, raw_line in enumerate(
        src.read_text(encoding="utf-8", errors="replace").splitlines(), 1
    ):
        try:
            net = parse_network(raw_line)
        except ValueError:
            invalid_count += 1
            print(
                f"[WARN] {src}:{lineno} invalid entry skipped: {raw_line!r}",
                file=sys.stderr,
            )
            continue

        if net is None:
            continue
        if net.version == 4:
            v4_nets.append(net)  # type: ignore[arg-type]
        else:
            v6_nets.append(net)  # type: ignore[arg-type]

    return v4_nets, v6_nets, invalid_count


def write_list(path: Path, entries: list[str], *, dry_run: bool) -> None:
    """Write newline-delimited CIDR entries to disk unless dry-run is set."""
    if dry_run:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(entries) + ("\n" if entries else ""), encoding="utf-8")


def main() -> int:
    """Parse CLI arguments, iterate through input files, and write split/merged lists."""
    parser = argparse.ArgumentParser(description="Split mixed IPv4/IPv6 lists.")
    parser.add_argument("input_dir", type=Path, help="Directory containing source list files")
    parser.add_argument(
        "-o", "--output-dir", type=Path, default=Path("./split_lists"), help="Output directory"
    )
    parser.add_argument(
        "--glob", default="*.txt", help="File glob pattern inside input_dir (default: *.txt)"
    )
    parser.add_argument("--recursive", action="store_true", help="Recurse into subdirectories")
    parser.add_argument(
        "--no-aggregate", action="store_true", help="Keep CIDRs without collapsing/merging"
    )
    parser.add_argument(
        "--merge-all",
        action="store_true",
        help="Merge all inputs into merged_v4.txt and merged_v6.txt instead of per-file outputs",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report counts without writing files")
    args = parser.parse_args()

    if not args.input_dir.is_dir():
        print(f"Input directory does not exist: {args.input_dir}", file=sys.stderr)
        return 1

    files = sorted(
        p
        for p in (
            args.input_dir.rglob(args.glob) if args.recursive else args.input_dir.glob(args.glob)
        )
        if p.is_file()
        and not p.name.endswith(("_v4.txt", "_v6.txt"))
        and p.name not in ("merged_v4.txt", "merged_v6.txt")
    )

    aggregate = not args.no_aggregate
    merged_v4: list[ipaddress.IPv4Network] = []
    merged_v6: list[ipaddress.IPv6Network] = []
    total_v4 = total_v6 = total_invalid = 0

    for src in files:
        v4_nets, v6_nets, bad_n = collect_networks(src)
        total_invalid += bad_n

        if args.merge_all:
            merged_v4.extend(v4_nets)
            merged_v6.extend(v6_nets)
            print(f"{src.name}: raw_v4={len(v4_nets)} raw_v6={len(v6_nets)} invalid={bad_n}")
        else:
            v4_out = format_networks(v4_nets, aggregate=aggregate)  # type: ignore[arg-type]
            v6_out = format_networks(v6_nets, aggregate=aggregate)  # type: ignore[arg-type]
            stem = src.stem
            write_list(args.output_dir / f"{stem}_v4.txt", v4_out, dry_run=args.dry_run)
            write_list(args.output_dir / f"{stem}_v6.txt", v6_out, dry_run=args.dry_run)
            total_v4 += len(v4_out)
            total_v6 += len(v6_out)
            print(f"{src.name}: v4={len(v4_out)} v6={len(v6_out)} invalid={bad_n}")

    if args.merge_all:
        v4_out = format_networks(merged_v4, aggregate=aggregate)  # type: ignore[arg-type]
        v6_out = format_networks(merged_v6, aggregate=aggregate)  # type: ignore[arg-type]
        write_list(args.output_dir / "merged_v4.txt", v4_out, dry_run=args.dry_run)
        write_list(args.output_dir / "merged_v6.txt", v6_out, dry_run=args.dry_run)
        total_v4 = len(v4_out)
        total_v6 = len(v6_out)

    print(f"TOTAL: files={len(files)} v4={total_v4} v6={total_v6} invalid={total_invalid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())