"""Helpers for the SEC EDGAR web log analysis.

- lookup_region(ip): map an (anonymized) IP address to a country/region.
- Filing: parse dates, SIC industry code and addresses from an EDGAR filing index page.
"""
from bisect import bisect
from pathlib import Path
import re

import netaddr
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"

# IP ranges sorted by their lower bound: columns low, high, code, region
ips = pd.read_csv(DATA_DIR / "ip2location.csv")


def lookup_region(ip):
    """Return the region for an IP string such as "104.197.32.ihd".

    EDGAR anonymizes the last octet with letters, so letters are replaced by 0.
    The IP is converted to an integer and found with binary search (bisect)
    over the sorted range table, which is much faster than scanning every row.
    """
    ip = re.sub(r"[a-z]", "0", ip)
    ip_int = int(netaddr.IPAddress(ip))
    idx = bisect(ips["low"], ip_int) - 1
    return ips.iloc[idx]["region"]


class Filing:
    """Information extracted from one EDGAR filing index page (HTML)."""

    # Valid calendar-looking dates from 1900-2099, e.g. 2016-12-30
    DATE_RE = r"(?:19|20)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"

    def __init__(self, html):
        self.dates = re.findall(self.DATE_RE, html)

        # Standard Industrial Classification code, shown in links as "SIC=1234"
        sic_match = re.findall(r"SIC=(\d+)", html)
        self.sic = int(sic_match[0]) if sic_match else None

        # Business and mailing addresses live in <div class="mailer"> blocks
        self.addresses = []
        for addr_html in re.findall(r'<div class="mailer">(.*?)</div>', html, re.DOTALL):
            clean_addr = re.sub(r"<.*?>", "", addr_html).strip()
            clean_addr = re.sub(r"(Mailing|Business)\s+Address", "", clean_addr).strip()
            if clean_addr:
                self.addresses.append(clean_addr)

    def state(self):
        """Return the first two-letter state code followed by a ZIP code (e.g. "WI 53706"), or None."""
        for addr in self.addresses:
            match = re.search(r"\b([A-Z]{2})\s+\d{5}\b", addr)
            if match:
                return match.group(1)
        return None
