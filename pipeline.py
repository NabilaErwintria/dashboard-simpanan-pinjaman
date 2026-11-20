"""Pipeline harian: ambil berita Google News RSS -> tag bank/wilayah/topik/sentimen -> dedup -> data.js
Pakai:  python pipeline.py          (data nyata, butuh internet)
        python pipeline.py --demo   (data contoh sintetis, untuk uji tampilan)
Hanya library standar Python 3.9+."""
import json, re, sys, time, random, difflib, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).parent
STORE = ROOT / "data" / "articles.json"
KEEP_DAYS = 90

BANKS = {  # nama tampil -> alias (dicocokkan sebagai kata utuh)
    "BRI": ["bri", "bank rakyat indonesia", "brimo", "brilink"],
    "Mandiri": ["mandiri", "livin"],
    "BNI": ["bni", "bank negara indonesia"],
    "BCA": ["bca", "bank central asia"],
    "Bank Jatim": ["bank jatim", "bank jawa timur"],
    "BTN": ["btn"],
    "CIMB Niaga": ["cimb", "cimb niaga"],
}
PANTURA = ["Bojonegoro", "Gresik", "Lamongan", "Tuban"]
REGIONS = PANTURA + ["Surabaya", "Sidoarjo", "Malang", "Jember", "Kediri", "Banyuwangi",
                     "Madiun", "Jombang", "Mojokerto", "Pasuruan", "Probolinggo"]
TOPICS = {
    "Kredit & KUR": ["kur", "kredit", "pinjaman", "pembiayaan", "umkm", "plafon"],
    "Digital & aplikasi": ["aplikasi", "mobile", "brimo", "livin", "qris", "digital", "internet banking"],
    "Gangguan sistem": ["gangguan", "error", "down", "offline", "eror", "tidak bisa", "maintenance"],
    "Fraud & keamanan": ["penipuan", "phishing", "bobol", "skimming", "korupsi", "pembobolan", "hoaks", "scam"],
    "Ekspansi & layanan": ["cabang", "kantor", "atm", "agen", "buka", "resmikan", "brilink", "ekspansi"],
    "Kinerja keuangan": ["laba", "npl", "dpk", "aset", "kinerja", "saham", "dividen"],
    "CSR & program": ["csr", "bantuan", "beasiswa", "donasi", "pelatihan", "program", "desa"],
    "Regulasi": ["ojk", "bi ", "regulasi", "aturan", "suku bunga", "sanksi"],
}
POS = ["laba", "naik", "tumbuh", "resmikan", "penghargaan", "bantuan", "sukses", "meningkat", "terbaik", "dukung", "salurkan", "kolaborasi"]
NEG = ["gangguan", "penipuan", "korupsi", "bobol", "macet", "turun", "rugi", "keluhan", "error", "eror", "tersangka", "sanksi", "phishing", "skimming", "hilang", "protes", "gagal"]

def has(text, words):
    return any(re.search(r"\b" + re.escape(w.strip()) + r"\b", text) for w in words)

def tag(title):
    t = title.lower()
    banks = [b for b, al in BANKS.items() if has(t, al)]
    region = next((r for r in REGIONS if r.lower() in t), "")
    topic = next((k for k, w in TOPICS.items() if has(t, w)), "Lainnya")
    s = sum(w in t for w in POS) - sum(w in t for w in NEG)
    return banks, region, topic, ("positif" if s > 0 else "negatif" if s < 0 else "netral")

def fetch(query):
    url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(query + " when:7d") + "&hl=id&gl=ID&ceid=ID:id"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (pantau-bank-jatim)"})
    out = []
    with urllib.request.urlopen(req, timeout=20) as r:
        for it in ET.fromstring(r.read()).iter("item"):
            title = (it.findtext("title") or "").strip()
            src = it.findtext("source") or ""
            if src and title.endswith(" - " + src):
                title = title[: -len(src) - 3]
            try:
                d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc)
            except Exception:
                continue
            out.append({"title": title, "link": it.findtext("link"), "source": src, "date": d.isoformat()})
    return out

def collect():
    queries = [f"{b} Jawa Timur" for b in BANKS] + [f"{b} {c}" for b in ("BRI", "Mandiri", "BNI", "BCA") for c in PANTURA]
    seen = {}
    for q in queries:
        try:
            for a in fetch(q):
                seen[a["link"]] = a
        except Exception as e:
            print("GAGAL:", q, e, file=sys.stderr)  # sumber gagal tidak menghentikan pipeline
        time.sleep(0.6)
    rows = []
    for a in seen.values():
        a["banks"], a["region"], a["topic"], a["sentiment"] = tag(a["title"])
        if a["banks"]:
            rows.append(a)
    return rows

def cluster(rows):
    """Satu isu diberitakan banyak media -> satu klaster. 'dup' = jumlah media lain."""
    rows = sorted(rows, key=lambda a: a["date"])
    reps = []
    for a in rows:
        norm = re.sub(r"\W+", " ", a["title"].lower()).strip()
        for r in reps:
            if r["_n"] == norm or difflib.SequenceMatcher(None, r["_n"], norm).ratio() > 0.78:
                r["dup"] += 1
                break
        else:
            a["_n"], a["dup"] = norm, 0
            reps.append(a)
    for r in reps:
        r.pop("_n")
    return reps

def demo():
    random.seed(7)
    tpl = [("{b} resmikan kantor baru di {r}", "positif"), ("Gangguan aplikasi {b} dikeluhkan nasabah di {r}", "negatif"),
           ("{b} salurkan KUR untuk UMKM di {r}", "positif"), ("Waspada penipuan mengatasnamakan {b} di {r}", "negatif"),
           ("Laba {b} tumbuh, kredit di {r} meningkat", "positif"), ("{b} gelar pelatihan UMKM desa di {r}", "netral"),
           ("OJK terbitkan aturan baru, {b} menyesuaikan di {r}", "netral"), ("Kredit macet {b} di {r} jadi sorotan", "negatif")]
    w = {"BRI": 5, "Mandiri": 4, "BNI": 3, "BCA": 3, "Bank Jatim": 3, "BTN": 1, "CIMB Niaga": 1}
    now, rows = datetime.now(timezone.utc), []
    for i in range(420):
        b = random.choices(list(w), list(w.values()))[0]
        t, _ = random.choice(tpl)
        r = random.choice(REGIONS)
        title = t.format(b=b, r=r)
        d = now - timedelta(days=random.random() ** 1.3 * 60, hours=random.random() * 6)
        if b == "BRI" and d > now - timedelta(days=1) and random.random() < .5:
            title = f"Gangguan aplikasi BRI dikeluhkan nasabah di {r}"
        banks, region, topic, sent = tag(title)
        rows.append({"title": title, "link": "#contoh", "source": random.choice(["Contoh Media", "Jatim Contoh", "Berita Contoh"]),
                     "date": d.isoformat(), "banks": banks, "region": region, "topic": topic, "sentiment": sent, "dup": random.choice([0, 0, 1, 3])})
    return rows

def main():
    is_demo = "--demo" in sys.argv
    if is_demo:
        arts = demo()
    else:
        old = json.loads(STORE.read_text("utf-8")) if STORE.exists() else []
        merged = {a["link"]: a for a in old}
        merged.update({a["link"]: a for a in collect()})
        cut = (datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)).isoformat()
        arts = [a for a in cluster([a for a in merged.values() if a["date"] >= cut])]
        STORE.write_text(json.dumps(arts, ensure_ascii=False), "utf-8")
    arts.sort(key=lambda a: a["date"], reverse=True)
    data = {"generated": datetime.now(timezone.utc).isoformat(), "demo": is_demo, "banks": list(BANKS),
            "topics": list(TOPICS) + ["Lainnya"], "regions": REGIONS, "pantura": PANTURA, "articles": arts}
    (ROOT / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";", "utf-8")
    print(f"{len(arts)} artikel ditulis ke data.js ({'DEMO' if is_demo else 'nyata'})")

if __name__ == "__main__":
    main()
