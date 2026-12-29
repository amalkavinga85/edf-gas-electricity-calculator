"""Refresh the EDF rates saved inside index.html from EDF's open tariff API.

Run:  python update_rates.py      (standard library only)
"""
import datetime, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.edfgb-kraken.energy/v1/products/"
REGIONS = "ABCDEFGHJKLMNP"
SINCE = "2026-04-01"  # drop rates that ended before this day


def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except OSError:
            if attempt == 2:
                raise


def day(stamp):
    """UK calendar day. Rates change at UK midnight: 23:00Z in summer, 00:00Z in winter."""
    if not stamp:
        return None
    t = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(datetime.timezone.utc)
    return (t + datetime.timedelta(hours=1)).date().isoformat()


def rows(job):
    code, region, fuel, kind = job
    group, letter = ("gas", "G") if fuel == "gas" else ("electricity", "E")
    data = get(f"{API}{code}/{group}-tariffs/{letter}-1R-{code}-{region}/{kind}/?page_size=100")
    out = [[day(r["valid_from"]), day(r["valid_to"]), round(r["value_inc_vat"], 3),
            {"DIRECT_DEBIT": "D", "NON_DIRECT_DEBIT": "N"}.get(r["payment_method"], ""),
            round((r["value_inc_vat"] / r["value_exc_vat"] - 1) * 100) if r["value_exc_vat"] else 0] for r in data["results"]]
    return [r for r in out if not r[1] or r[1] > SINCE]


def main():
    products = get(API + "?page_size=100")["results"]
    names = {p["code"]: p["display_name"] for p in products
             if p["code"] == "EDF_STANDARD_VARIABLE"
             or (p["code"].startswith("EDF_SIMPLY_") and not p["is_prepay"] and not p["is_business"])}
    if "EDF_STANDARD_VARIABLE" not in names:
        sys.exit("EDF's standard variable tariff is missing; index.html was not changed.")
    names = dict(sorted(names.items(), key=lambda n: n[0] != "EDF_STANDARD_VARIABLE"))
    jobs = [(c, r, f, k) for c in names for r in REGIONS for f in ("gas", "elec")
            for k in ("standard-unit-rates", "standing-charges")]
    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(rows, jobs))
    empty = [j for j, r in zip(jobs, results) if not r]
    if empty:
        sys.exit(f"No rates returned for {empty[:3]}; index.html was not changed.")
    rates = {}
    for (c, r, f, k), v in zip(jobs, results):
        rates.setdefault(c, {}).setdefault(r, {}).setdefault(f, []).append(v)
    saved = json.dumps({"saved": datetime.date.today().isoformat(), "names": names, "rates": rates},
                       separators=(",", ":")).replace("<", "\\u003c")
    html = open("index.html", encoding="utf-8").read()
    html, n = re.subn(r'(<script type="application/json" id="edf">).*?(</script>)',
                      lambda m: m[1] + saved + m[2], html, flags=re.S)
    if n != 1:
        sys.exit("Could not find the saved rates in index.html.")
    open("index.html", "w", encoding="utf-8", newline="\n").write(html)
    print(f"Saved {len(names)} tariffs, {len(jobs)} rate lists, {len(saved) // 1024} KB")


if __name__ == "__main__":
    main()
