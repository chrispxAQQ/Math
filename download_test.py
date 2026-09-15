#!/usr/bin/env python3
"""Download Feishu file - sequential range download."""
import requests
import os
import time

TOKEN = "t-g1046lgANY2KJZFHEYROPMBUUGNHMPAERO2SS5JD"
FILE_KEY = "file_v3_0012s_cf3be813-fa02-4e7c-b641-477b8f359b5g"
MESSAGE_ID = "om_x100b6c4cc5eaccb0c185129feef1564"
OUTPUT = "/home/ubuntu/Math/Envision_G4.pdf"

def download_range(start, end):
    url = f"https://open.feishu.cn/open-apis/im/v1/messages/{MESSAGE_ID}/resources/{FILE_KEY}?type=file"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Range": f"bytes={start}-{end}"
    }
    r = requests.get(url, headers=headers, timeout=120)
    return r

# Find valid range size
print("Testing range request...")
r = download_range(0, 0)
cr = r.headers.get("Content-Range", "")
total_size = int(cr.split("/")[1])
print(f"Total size: {total_size} bytes ({total_size/1024/1024:.1f}MB)")

# Try larger ranges for testing
for test_end in [1024*1024-1, 5*1024*1024-1, 50*1024*1024-1]:
    r = download_range(0, test_end)
    print(f"Range 0-{test_end}: HTTP {r.status_code}")
    if r.status_code == 206:
        print(f"  OK - got {len(r.content)} bytes")
    else:
        print(f"  FAIL - {r.text[:100]}")

print("\nDirect full download attempt...")
r = download_range(0, total_size-1)
print(f"Full download: HTTP {r.status_code}")
if r.status_code == 206:
    data = r.content
    with open(OUTPUT, "wb") as f:
        f.write(data)
    print(f"✅ Saved {len(data)} bytes to {OUTPUT}")
elif r.status_code == 200:
    data = r.content
    with open(OUTPUT, "wb") as f:
        f.write(data)
    print(f"✅ Saved {len(data)} bytes to {OUTPUT}")
else:
    print(f"Response: {r.text[:300]}")
