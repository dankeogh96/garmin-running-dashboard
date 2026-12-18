#!/usr/bin/env python3
"""One-time local login to Garmin Connect.

Run this on your own computer. It logs in (asking for an MFA code if Garmin
requires one) and exports your session tokens as ONE base64 string, ready to
paste into a GitHub Secret named GARMIN_TOKENS.

    python auth_setup.py
"""
import base64
import getpass
import os
import subprocess
import sys

from garminconnect import Garmin

OUT_FILE = "garmin_tokens.b64"


def main() -> int:
    email = input("Garmin Connect email: ").strip()
    password = getpass.getpass("Garmin Connect password: ")

    api = Garmin(
        email,
        password,
        prompt_mfa=lambda: input("MFA code (check your email/app): ").strip(),
    )
    try:
        api.login()
    except Exception as exc:  # noqa: BLE001
        print(f"\nLogin failed: {exc}", file=sys.stderr)
        return 1

    try:
        print(f"Logged in as: {api.get_full_name()}")
    except Exception:  # noqa: BLE001
        print("Logged in.")

    token_json = api.client.dumps()
    token_b64 = base64.b64encode(token_json.encode("utf-8")).decode("ascii")

    # Write with owner-only permissions (file is git-ignored).
    fd = os.open(OUT_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(token_b64)

    copied = False
    if sys.platform == "darwin":
        try:
            subprocess.run(["pbcopy"], input=token_b64.encode(), check=True)
            copied = True
        except Exception:  # noqa: BLE001
            pass

    print(f"\nTokens saved to ./{OUT_FILE}" + (" and copied to your clipboard." if copied else "."))
    print("Next: GitHub repo -> Settings -> Secrets and variables -> Actions ->")
    print("New repository secret -> name: GARMIN_TOKENS -> paste the string.")
    print("Treat it like a password. Delete the file afterwards if you like.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
