"""Sum step times by kind from run.py logs: calibration (S3) vs steps that read no network."""
import re, sys
for path in sys.argv[1:]:
    txt = open(path, encoding="utf-8").read()
    steps = re.findall(r"^--- (.+?): .*?\n(?:.*\n)*?\s+([\d.]+) s, work folder", txt, re.M)
    cal = geo = land = det = p9 = chk = 0.0
    for name, s in steps:
        s = float(s)
        if "calibrate" in name: cal += s
        elif "georeference" in name: geo += s
        elif name.startswith("6"): land += s
        elif name.startswith("8"): det += s
        elif name.startswith("9"): p9 += s
        else: chk += s
    print(f"{path}\n  check {chk:.1f} calib {cal:.1f} georef {geo:.1f} land {land:.1f} detect {det:.1f} step9 {p9:.1f}"
          f" | steps3-8 {cal+geo+land+det:.1f} | no-network 5-8 {geo+land+det:.1f} | all timed {chk+cal+geo+land+det+p9:.1f}")
