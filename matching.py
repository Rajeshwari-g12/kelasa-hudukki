"""Matching rule (Week 9):
   1. Skill must match (hard filter)
   2. Score = 60 x A + 40 x L
        A = availability (0..1): 0.5 for day match + 0.5 for shift match
        L = locality (1 if same locality, else 0)
   3. Ties are broken by higher daily wage.
"""
from datetime import datetime


def weekday(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").weekday()  # 0=Mon


def availability(worker_days, worker_shift, job_day, job_shift):
    day_ok = job_day in worker_days
    shift_ok = "full" in (worker_shift, job_shift) or worker_shift == job_shift
    return (0.5 if day_ok else 0.0) + (0.5 if shift_ok else 0.0)


def locality(worker_loc, job_loc):
    return 1.0 if worker_loc == job_loc else 0.0


def score(a, l):
    return 60 * a + 40 * l


def _days(worker):
    return {int(d) for d in str(worker["days"]).split(",") if d != ""}


def _pair(worker, job):
    a = availability(_days(worker), worker["shift"],
                     weekday(job["job_date"]), job["shift"])
    l = locality(worker["locality_id"], job["locality_id"])
    return score(a, l)


def rank_jobs(worker, jobs):
    """Jobs for a worker, best first."""
    out = [{"job": j, "score": _pair(worker, j), "pct": round(_pair(worker, j))}
           for j in jobs if j["skill_id"] == worker["skill_id"]]
    out.sort(key=lambda r: (-r["score"], -r["job"]["wage"]))
    return out


def rank_workers(job, workers):
    """Workers for a job, best first. Only workers who gave consent."""
    out = [{"worker": w, "score": _pair(w, job), "pct": round(_pair(w, job))}
           for w in workers
           if w["skill_id"] == job["skill_id"] and w["consent"] == 1]
    out.sort(key=lambda r: (-r["score"], r["worker"]["id"]))
    return out
