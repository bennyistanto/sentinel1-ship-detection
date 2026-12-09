import hashlib, sys
from pathlib import Path
R = Path("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection")
for d in ["checks/M2_labels", "checks/M2_labels2", "checks/M2_crops"]:
    base = R / d
    sums = base / "SHA256SUMS"
    raw = sums.read_bytes()
    print(d, "SHA256SUMS raw", hashlib.sha256(raw).hexdigest(), "LF", hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), "crlf in sums:", b"\r\n" in raw)
    listed = set()
    bad = 0
    for line in raw.decode().splitlines():
        h, name = line.split(None, 1)
        listed.add(name)
        p = base / name
        b = p.read_bytes()
        lf = hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()
        rawh = hashlib.sha256(b).hexdigest()
        ok = lf == h
        if not ok: bad += 1
        print(f"  {'OK ' if ok else 'BAD'} {name} crlf={b.count(b'\r\n')} rawmatch={rawh == h}")
    on_disk = {str(p.relative_to(base)).replace("\\", "/") for p in base.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    print("  not listed:", sorted(on_disk - listed), "listed missing:", sorted(listed - on_disk), "bad", bad)
