"""Download free HistData.com ASCII M1 bars (bid). Yearly files for complete years, monthly for current year."""
import re, sys, os, time, requests
OUT = 'fb-scalping-strategy-2026-11-28/data/raw_histdata'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0'}
def get(pair, year, month=None):
    tag = f"{year}" if month is None else f"{year}{month:02d}"
    fn = f"{OUT}/HISTDATA_{pair}_M1_{tag}.zip"
    if os.path.exists(fn) and os.path.getsize(fn) > 1000: return fn
    page = f"https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{pair.lower()}/{year}" + ("" if month is None else f"/{month}")
    s = requests.Session(); s.headers.update(UA)
    h = s.get(page, timeout=60).text
    tk = re.search(r'name="tk" id="tk" value="([^"]+)"', h)
    if not tk: print('no tk', pair, tag); return None
    data = dict(tk=tk.group(1), date=str(year), datemonth=tag, platform='ASCII', timeframe='M1', fxpair=pair)
    r = s.post('https://www.histdata.com/get.php', data=data, headers={'Referer': page}, timeout=300)
    if r.status_code != 200 or r.content[:2] != b'PK': print('fail', pair, tag, r.status_code, r.content[:100]); return None
    open(fn, 'wb').write(r.content); print('ok', pair, tag, len(r.content)); return fn
if __name__ == '__main__':
    for pair in sys.argv[1:]:
        for y in range(2016, 2026): get(pair, y); time.sleep(1)
        for m in range(1, 12): get(pair, 2026, m); time.sleep(1)
