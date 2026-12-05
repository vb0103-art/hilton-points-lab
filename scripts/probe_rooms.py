"""Rooms.aero connectivity probe; no public rate publication."""
import calendar
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

def week(today):
    y, m = today.year + (today.month == 12), today.month % 12 + 1
    anchor = dt.date(y, m, min(today.day, calendar.monthrange(y,m)[1]))
    start = anchor + dt.timedelta(days=(-anchor.weekday()) % 7)
    return start, start + dt.timedelta(days=6)

def get(endpoint, params, key):
    url = "https://rooms.aero/partnerapi/" + endpoint + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Partner-Authorization":key,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as res:
        data = json.load(res)
    if not isinstance(data,dict) or not isinstance(data.get("data"),list):
        raise ValueError("Unexpected API response envelope")
    return data

def main():
    key = os.environ.get("ROOMS_API_KEY","").strip()
    if not key:
        print("BLOCKED: ROOMS_API_KEY not configured")
        return 2
    start,end = week(dt.datetime.now(ZoneInfo("Asia/Seoul")).date())
    try:
        search = get("search", {"location":"Kyoto, Japan","source":"hilton","start_date":start,"end_date":end,"nights":1,"take":100},key)
        matches = [x["hotel"] for x in search["data"] if isinstance(x.get("hotel"),dict) and "roku kyoto" in str(x["hotel"].get("name","")).casefold()]
        ids = {h.get("id") for h in matches if h.get("id")}
        if len(ids)!=1:
            print("UNVERIFIED: exact ROKU KYOTO match unavailable or ambiguous; no rates written")
            return 3
        rates = get("availability", {"hotel_id":next(iter(ids)),"source":"hilton","start_date":start,"end_date":end,"nights":1,"rate_type":"any","room_type":"standard","take":100},key)
        dates = set()
        for r in rates["data"]:
            if (r.get("source")=="hilton" and r.get("num_nights")==1 and str(start)<=str(r.get("arrival_date",""))<=str(end) and r.get("standard_award_available") is True and r.get("standard_cash_available") is True and isinstance(r.get("standard_award_cost"),int) and r["standard_award_cost"]>0 and isinstance(r.get("standard_cash_cost"),int) and r["standard_cash_cost"]>0 and r.get("cash_currency_code") and r.get("last_checked_at")):
                dates.add(r["arrival_date"])
        print(f"API connected; week {start} to {end}; paired candidate days {len(dates)}/7.")
        print("Not verified: taxes, occupancy, rate conditions, standard reward classification and publication rights. No rates persisted.")
        return 0 if dates else 3
    except urllib.error.HTTPError as e:
        print(f"API returned HTTP {e.code}; no rates written")
        return 4
    except (urllib.error.URLError, ValueError, KeyError, TypeError):
        print("Network or response validation failed; no rates written")
        return 4

if __name__=="__main__":
    sys.exit(main())
