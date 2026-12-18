"""Make ad-free codes. Usage: python3 gen_codes.py 10
Prints the codes to give to buyers and stores only their hashes in ads_config.json (so rebuild and push afterwards)."""
import hashlib, json, secrets, sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
cfg = json.load(open("ads_config.json"))
alpha = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
new = []
for _ in range(n):
    c = "".join(secrets.choice(alpha) for _ in range(12))
    new.append(c)
    cfg.setdefault("codes", []).append(hashlib.sha256(c.encode()).hexdigest())
json.dump(cfg, open("ads_config.json", "w"), indent=1)
for c in new:
    print("-".join([c[:4], c[4:8], c[8:]]))
