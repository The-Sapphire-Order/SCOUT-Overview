import json
import os
import re
import urllib.request
from pathlib import Path

API_URL = os.environ["SCOUT_STATS_URL"]

request = urllib.request.Request(
    API_URL,
    headers={"User-Agent": "SCOUT-README-Sync/1.0"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    stats = json.load(response)

if stats.get("status") != "online":
    raise RuntimeError("S.C.O.U.T. API is unavailable.")

# Validate statistics
required_fields = [
    "totalDetections",
    "activeThreats",
    "flaggedGroupsCount",
    "terminatedAccounts"
]

for field in required_fields:
    if type(stats.get(field)) is not int or stats[field] < 0:
        raise ValueError(f"Invalid statistic: {field}")

total = stats["totalDetections"]
active = stats["activeThreats"]
groups = stats["flaggedGroupsCount"]
terminated = stats["terminatedAccounts"]

if total == 0 or active == 0 or groups == 0 or terminated == 0:
    raise ValueError("Unexpected zero count. Update cancelled.")

if total != active + terminated:
    raise ValueError("Inconsistent detection statistics.")

table = f"""<!-- SCOUT-STATS-START -->
| Metric | Count | Meaning |
|---|---|---|
| **Total Detections** | **{total:,}** | Accounts identified by S.C.O.U.T. |
| **Active Threats** | **{active:,}** | Flagged accounts that moderation has not removed |
| **Flagged Groups** | **{groups:,}** | ERP and fetish groups in the flagged list |
| **Accounts Terminated** | **{terminated:,}** | Detected by S.C.O.U.T., later banned by Roblox |
<!-- SCOUT-STATS-END -->"""

readme = Path("README.md")
original = readme.read_text(encoding="utf-8")

updated, replacements = re.subn(
    r"<!-- SCOUT-STATS-START -->.*?<!-- SCOUT-STATS-END -->",
    lambda match: table,
    original,
    flags=re.DOTALL
)

if replacements != 1:
    raise RuntimeError("Expected exactly one statistics section.")

if updated != original:
    readme.write_text(updated, encoding="utf-8")
    print("S.C.O.U.T. statistics successfully updated.")
else:
    print("Statistics unchanged. No update required.")
