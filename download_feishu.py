#!/usr/bin/env python3
"""Download Feishu file in 5MB chunks sequentially."""
import requests
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

TOKEN = "t-g1046lgANY2KJZFHEYROPMBUUGNHMPAERO2SS5JD"
FILE_KEY = "file_v3_0012s_cf3be813-fa02-4e7c-b641-477b8f359b5g"
MESSAGE_ID = "om_x100b6c4cc5eaccb0c185129feef1564"
OUTPUT = "/home/ubuntu/Math/Envision_G4.pdf"
CHUNK_SIZE = 5 * 1024 * 1024  # 5MB chunks
MAX_WORKERS = 3

def get_total_size():
    url = f"https://open.feishu.cn/open-apis/im/v1/messages/{MESSAGE_ID}/resources/{FILE_KEY}?type=file"
    headers = {"Authorization": f"Bearer {TOKEN}", "Range": "bytes=0-0"}
    r = requests.get(url, headers=headers, timeout=30)
    cr = r.headers.get("Content-Range", "")
    return int(cr.split("/")[1])

def download_chunk(start, end, chunk_idx):
    url = f"https://open.feishu.cn/open-apis/im/v1/messages/{MESSAGE_ID}/resources/{FILE_KEY}?type=file"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Range": f"bytes={start}-{end}"
    }
    for attempt in range(5):
        try:
            r = requests.get(url, headers=headers, timeout=120)
            if r.status_code == 206:
                data = r.content
                expected = end - start + 1
                if len(data) != expected:
                    print(f"  Chunk {chunk_idx}: expected {expected}, got {len(data)} - retry")
                    time.sleep(2)
                    continue
                print(f"  Chunk {chunk_idx}: {len(data)/1024/1024:.1f}MB ✓")
                return data, chunk_idx, start
            else:
                print(f"  Chunk {chunk_idx}: HTTP {r.status_code} - retry {attempt+1}")
                time.sleep(2)
        except Exception as e:
            print(f"  Chunk {chunk_idx}: {e} - retry {attempt+1}")
            time.sleep(5)
    raise Exception(f"Chunk {chunk_idx} failed")

def main():
    print("Getting file size...")
    total = get_total_size()
    print(f"Total: {total/1024/1024:.1f}MB ({total} bytes)")

    chunks = []
    s = 0
    i = 0
    while s < total:
        e = min(s + CHUNK_SIZE - 1, total - 1)
        chunks.append((s, e, i))
        s = e + 1
        i += 1
    print(f"Downloading {len(chunks)} chunks ({MAX_WORKERS} parallel)...")

    start_time = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futures = {ex.submit(download_chunk, s, e, i): i for s, e, i in chunks}
        for f in as_completed(futures):
            r = f.result()
            results.append(r)

    results.sort(key=lambda x: x[1])  # sort by chunk_idx
    
    elapsed = time.time() - start_time
    total_downloaded = sum(len(r[0]) for r in results)
    print(f"\nDownloaded {total_downloaded/1024/1024:.1f}MB in {elapsed:.0f}s ({total_downloaded/1024/1024/elapsed*60:.0f}MB/min)")

    print("Writing file...")
    with open(OUTPUT, "wb") as f:
        for data, _, _ in results:
            f.write(data)

    actual = os.path.getsize(OUTPUT)
    if actual == total:
        print(f"✅ Done! {OUTPUT} ({actual/1024/1024:.1f}MB)")
    else:
        print(f"❌ Size mismatch: {actual} vs {total}")

if __name__ == "__main__":
    main()
