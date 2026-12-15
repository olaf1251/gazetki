"""Zamienia oferty.json na gazetki.ics, ktory pobiera Home Assistant.
Oferta: {"sklep": "B" albo "L", "nazwa": "...", "od": "RRRR-MM-DD", "do": "RRRR-MM-DD", "opis": "od ... | cena ... | szt ... | jedn ..."}"""
import datetime as d, hashlib, json, re
LISTY = {"B": "todo.gazetka_biedronki", "L": "todo.gazetka_lidla"}
esc = lambda s: s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", " ")
def zlam(s):
    out, cur = [], ""
    for z in s:
        if len((cur + z).encode()) > 72:
            out.append(cur); cur = " "
        cur += z
    return "\r\n".join(out + [cur])
w = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//gazetki//PL"]
widziane = set()
for o in json.load(open("oferty.json", encoding="utf-8"))["oferty"]:
    od, do = d.date.fromisoformat(o["od"]), d.date.fromisoformat(o["do"])
    assert od <= do, o
    assert " – " in o["nazwa"], ("brak ' – ' w nazwie", o)
    assert re.fullmatch(r"od \d{4}-\d\d-\d\d( \| cena \d+(\.\d+)? \| szt \d+ \| jedn \d+(\.\d+)?/.+)?", o["opis"]), ("zly opis", o)
    assert o["opis"][3:13] == o["od"], ("inna data w opisie", o)
    k = (o["sklep"], o["nazwa"], o["do"])
    if k in widziane: continue
    widziane.add(k)
    w += ["BEGIN:VEVENT", "UID:" + hashlib.sha1("|".join(k).encode()).hexdigest() + "@gazetki", "DTSTAMP:20260101T000000Z",
          "DTSTART;VALUE=DATE:" + od.strftime("%Y%m%d"), "DTEND;VALUE=DATE:" + (do + d.timedelta(1)).strftime("%Y%m%d"),
          "SUMMARY:" + esc(o["nazwa"]), "DESCRIPTION:" + esc(o["opis"]), "LOCATION:" + LISTY[o["sklep"]], "END:VEVENT"]
spr = json.load(open("oferty.json", encoding="utf-8")).get("sprawdzono")
if spr:
    x = d.date.fromisoformat(spr)
    w += ["BEGIN:VEVENT", "UID:sprawdzono@gazetki", "DTSTAMP:20260101T000000Z", "DTSTART;VALUE=DATE:" + x.strftime("%Y%m%d"),
          "DTEND;VALUE=DATE:" + (x + d.timedelta(1)).strftime("%Y%m%d"), "SUMMARY:Sprawdzono gazetki", "LOCATION:sprawdzono", "END:VEVENT"]
w.append("END:VCALENDAR")
open("gazetki.ics", "w", encoding="utf-8", newline="").write("\r\n".join(map(zlam, w)) + "\r\n")
print("ofert:", len(widziane))
