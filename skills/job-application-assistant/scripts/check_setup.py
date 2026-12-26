#!/usr/bin/env python3
"""Report whether a supported browser is installed. Changes nothing."""
import platform
import sys

from letter import find_browser

browser = find_browser()
print(f"system: {platform.system()}, python {platform.python_version()}")
print(f"browser: {browser}" if browser else "browser: MISSING, see references/browser-setup.md")
sys.exit(0 if browser else 1)
