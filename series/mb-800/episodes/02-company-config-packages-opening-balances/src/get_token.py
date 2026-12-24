#!/usr/bin/env python3
"""Get a delegated Business Central API token with a device-code sign-in, for src/bc_online.py.

Needs a public-client app registration in your tenant with the delegated Dynamics 365 Business Central API permission
and admin consent. Its client ID and the tenant come from the environment, never from a file in the repo:
  MB800_API_CLIENT_ID   the app's client ID
  MB800_TENANT          the tenant (domain or ID; default: organizations)
Usage (the token goes into a variable and is never shown):
  $env:BC_TOKEN = (python src/get_token.py)        # PowerShell
  export BC_TOKEN="$(python src/get_token.py)"      # bash
The device-code instructions go to stderr; stdout carries only the token.
"""
from __future__ import annotations

import os
import sys

SCOPE = ["https://api.businesscentral.dynamics.com/.default"]


def main() -> int:
    client_id = os.environ.get("MB800_API_CLIENT_ID")
    if not client_id:
        print("set MB800_API_CLIENT_ID first: the client ID of your app registration", file=sys.stderr)
        return 2
    import msal  # lazy: tests and offline runs don't need it

    app = msal.PublicClientApplication(client_id, authority="https://login.microsoftonline.com/" + (os.environ.get("MB800_TENANT") or "organizations"))
    flow = app.initiate_device_flow(scopes=SCOPE)
    if "user_code" not in flow:
        print("could not start the device code sign-in", file=sys.stderr)
        return 2
    print(flow["message"], file=sys.stderr)  # sign in on another screen or device
    result = app.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        print(f"sign-in failed: {result.get('error')}", file=sys.stderr)
        return 2
    sys.stdout.write(result["access_token"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
