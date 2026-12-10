#!/usr/bin/env python3
"""Check every .mobileconfig in the repo.

All profiles: must parse as a property list, carry the required profile and
payload keys, hold exactly one cellular payload, and not share a UUID or
profile identifier with another file.

Profiles outside experiments/: must also use only the keys Apple documents for
the com.apple.cellular payload, with a single APN entry.

Exit status is 1 if any error is found. Warnings do not fail the check.
"""

from __future__ import annotations

import plistlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPERIMENTS = ROOT / "experiments"

UUID_RE = re.compile(r"^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$")
CELLULAR_TYPES = {"com.apple.cellular", "com.apple.apn.managed"}
COMMON_PAYLOAD_KEYS = {
    "PayloadType",
    "PayloadVersion",
    "PayloadIdentifier",
    "PayloadUUID",
    "PayloadDisplayName",
    "PayloadDescription",
    "PayloadOrganization",
}
# https://developer.apple.com/documentation/devicemanagement/cellular
CELLULAR_KEYS = {"APNs", "AttachAPN"}
APN_ITEM_KEYS = {
    "Name",
    "AuthenticationType",
    "Username",
    "Password",
    "ProxyServer",
    "ProxyPort",
    "AllowedProtocolMask",
    "AllowedProtocolMaskInRoaming",
    "AllowedProtocolMaskInDomesticRoaming",
    "EnableXLAT464",
}
ATTACH_APN_KEYS = {"Name", "AuthenticationType", "Username", "Password", "AllowedProtocolMask"}


def check_ids(obj: dict, where: str, errors: list[str]) -> None:
    for key in ("PayloadType", "PayloadVersion", "PayloadIdentifier", "PayloadUUID"):
        if key not in obj:
            errors.append(f"{where}: missing {key}")
    uuid = obj.get("PayloadUUID")
    if uuid is not None and not (isinstance(uuid, str) and UUID_RE.match(uuid)):
        errors.append(f"{where}: PayloadUUID is not a UUID: {uuid!r}")
    if "PayloadVersion" in obj and obj["PayloadVersion"] != 1:
        errors.append(f"{where}: PayloadVersion must be 1")


def check_documented_cellular(payload: dict, where: str, errors: list[str]) -> None:
    unknown = set(payload) - COMMON_PAYLOAD_KEYS - CELLULAR_KEYS
    if unknown:
        errors.append(f"{where}: undocumented payload keys {sorted(unknown)}")
    apns = payload.get("APNs", [])
    if "APNs" not in payload and "AttachAPN" not in payload:
        errors.append(f"{where}: neither APNs nor AttachAPN is set")
    if len(apns) > 1:
        errors.append(f"{where}: {len(apns)} APNs entries; only the first is used")
    for i, apn in enumerate(apns):
        if not apn.get("Name"):
            errors.append(f"{where}: APNs[{i}] has no Name")
        unknown = set(apn) - APN_ITEM_KEYS
        if unknown:
            errors.append(f"{where}: APNs[{i}] has undocumented keys {sorted(unknown)}")
    attach = payload.get("AttachAPN")
    if attach is not None:
        if not attach.get("Name"):
            errors.append(f"{where}: AttachAPN has no Name")
        unknown = set(attach) - ATTACH_APN_KEYS
        if unknown:
            errors.append(f"{where}: AttachAPN has undocumented keys {sorted(unknown)}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    seen_uuids: dict[str, str] = {}
    seen_identifiers: dict[str, str] = {}

    files = sorted(p for p in ROOT.rglob("*.mobileconfig") if ".git" not in p.parts)
    if not files:
        errors.append("no .mobileconfig files found")

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        experiment = EXPERIMENTS in path.parents
        try:
            with path.open("rb") as fh:
                profile = plistlib.load(fh)
        except Exception as exc:  # malformed XML or plist
            errors.append(f"{rel}: does not parse: {exc}")
            continue
        if not isinstance(profile, dict):
            errors.append(f"{rel}: top level is not a dictionary")
            continue

        check_ids(profile, rel, errors)
        if profile.get("PayloadType") != "Configuration":
            errors.append(f"{rel}: top-level PayloadType must be Configuration")
        if not profile.get("PayloadDisplayName"):
            errors.append(f"{rel}: missing PayloadDisplayName")

        identifier = profile.get("PayloadIdentifier")
        if isinstance(identifier, str):
            if identifier in seen_identifiers:
                errors.append(f"{rel}: PayloadIdentifier also used by {seen_identifiers[identifier]}")
            seen_identifiers[identifier] = rel
            if not experiment and identifier.startswith("com.example."):
                warnings.append(f"{rel}: placeholder identifier {identifier}")

        payloads = profile.get("PayloadContent")
        if not isinstance(payloads, list) or not payloads:
            errors.append(f"{rel}: PayloadContent is missing or empty")
            payloads = []

        cellular = [p for p in payloads if isinstance(p, dict) and p.get("PayloadType") in CELLULAR_TYPES]
        if len(cellular) != 1:
            errors.append(f"{rel}: expected exactly one cellular payload, found {len(cellular)}")

        for i, payload in enumerate(payloads):
            where = f"{rel}: payload {i}"
            if not isinstance(payload, dict):
                errors.append(f"{where}: not a dictionary")
                continue
            check_ids(payload, where, errors)
            if not experiment:
                if payload.get("PayloadType") != "com.apple.cellular":
                    errors.append(f"{where}: only com.apple.cellular is allowed outside experiments/")
                else:
                    check_documented_cellular(payload, where, errors)

        for obj in [profile, *[p for p in payloads if isinstance(p, dict)]]:
            uuid = obj.get("PayloadUUID")
            if isinstance(uuid, str):
                key = uuid.upper()
                if key in seen_uuids:
                    errors.append(f"{rel}: PayloadUUID {uuid} also used in {seen_uuids[key]}")
                seen_uuids[key] = rel

    for line in warnings:
        print(f"warning: {line}")
    for line in errors:
        print(f"error: {line}")
    print(f"{len(files)} profile(s) checked, {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
