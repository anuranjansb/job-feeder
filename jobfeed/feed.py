"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip().lower()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _strip_tracking(url):
    if not url:
        return url
    parts = urlsplit(url.strip())
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, "", ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j.get("company", "").strip().lower(),
            j.get("title", "").strip().lower(),
            normalize_city(j.get("city", "")).lower(),
            _strip_tracking(j.get("url", "")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    
    base = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j.get("city", "")))
        for j in dedupe(jobs)
    ]

    target_city = normalize_city(city).lower() if city and city.strip() else None
    query = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    results = []
    for job in base:
        if target_city and (job.get("city") or "").lower() != target_city:
            continue
        if query and query not in (job.get("title") or "").lower():
            continue
        results.append(job)

    results.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return results