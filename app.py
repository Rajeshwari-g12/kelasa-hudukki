"""Kelasa Hudukki / ಕೆಲಸ ಹುಡುಕಿ - job portal for daily-wage workers."""
import io
import os
import re
import sqlite3
from datetime import date

from flask import (Flask, abort, g, redirect, render_template, request,
                   send_file, session, url_for)

import db as dbmod
from matching import rank_jobs, rank_workers

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production")
app.config["DB"] = os.environ.get("KELASA_DB", os.path.join(BASE, "kelasa.db"))
FEEDBACK_URL = os.environ.get("FEEDBACK_URL", "")  # paste your Google Form link

TEXT = {
    "app_name": ("ಕೆಲಸ ಹುಡುಕಿ", "Kelasa Hudukki"),
    "tagline": ("ದಿನಗೂಲಿ ಕೆಲಸ, ಹತ್ತಿರದಲ್ಲೇ", "Daily work, close to you"),
    "need_work": ("ನನಗೆ ಕೆಲಸ ಬೇಕು", "I need work"),
    "need_workers": ("ನನಗೆ ಕೆಲಸಗಾರರು ಬೇಕು", "I need workers"),
    "register_worker": ("ಕೆಲಸಗಾರರ ನೋಂದಣಿ", "Worker registration"),
    "post_job": ("ಕೆಲಸ ಪೋಸ್ಟ್ ಮಾಡಿ", "Post a job"),
    "name": ("ಹೆಸರು", "Name"),
    "phone": ("ಫೋನ್ ಸಂಖ್ಯೆ (10 ಅಂಕೆ)", "Phone (10 digits)"),
    "skill": ("ಕೌಶಲ್ಯ", "Skill"),
    "days": ("ಲಭ್ಯವಿರುವ ದಿನಗಳು", "Available days"),
    "shift": ("ಸಮಯ", "Time"),
    "morning": ("ಬೆಳಿಗ್ಗೆ", "Morning"),
    "afternoon": ("ಮಧ್ಯಾಹ್ನ", "Afternoon"),
    "full": ("ಪೂರ್ಣ ದಿನ", "Full day"),
    "locality": ("ಪ್ರದೇಶ", "Locality"),
    "consent": ("ನನ್ನ ಹೆಸರು ಮತ್ತು ಫೋನ್ ಸಂಖ್ಯೆಯನ್ನು ಉದ್ಯೋಗದಾತರಿಗೆ ತೋರಿಸಲು ಒಪ್ಪುತ್ತೇನೆ",
                "I agree to show my name and phone to employers"),
    "submit": ("ಸಲ್ಲಿಸಿ", "Submit"),
    "shop": ("ಅಂಗಡಿ / ಸಂಸ್ಥೆಯ ಹೆಸರು", "Shop name"),
    "num_workers": ("ಎಷ್ಟು ಕೆಲಸಗಾರರು", "Workers needed"),
    "wage": ("ದಿನದ ಕೂಲಿ (₹)", "Wage per day (₹)"),
    "hours": ("ಗಂಟೆಗಳು", "Hours"),
    "date": ("ದಿನಾಂಕ", "Date"),
    "close_job": ("ಕೆಲಸ ಮುಚ್ಚಿ", "Close job"),
    "closed": ("ಮುಚ್ಚಲಾಗಿದೆ", "Closed"),
    "results_jobs": ("ನಿಮಗೆ ಹೊಂದುವ ಕೆಲಸಗಳು", "Jobs for you"),
    "results_workers": ("ನಿಮಗೆ ಹೊಂದುವ ಕೆಲಸಗಾರರು", "Workers for you"),
    "match": ("ಹೊಂದಾಣಿಕೆ", "match"),
    "per_day": ("/ದಿನ", "/day"),
    "hrs": ("ಗಂ", "hrs"),
    "show_contact": ("ಸಂಪರ್ಕ ತೋರಿಸಿ", "Show contact"),
    "call": ("ಕರೆ ಮಾಡಿ", "Call"),
    "whatsapp": ("ವಾಟ್ಸಾಪ್", "WhatsApp"),
    "no_results": ("ಈಗ ಹೊಂದುವ ಫಲಿತಾಂಶ ಇಲ್ಲ. ನಂತರ ನೋಡಿ.", "No matches yet. Please check later."),
    "back": ("ಹಿಂದೆ", "Back"),
    "home": ("ಮುಖಪುಟ", "Home"),
    "lookup": ("ನನ್ನ ಫಲಿತಾಂಶ ನೋಡಿ (ಫೋನ್ ಸಂಖ್ಯೆ)", "See my results (phone)"),
    "find": ("ಹುಡುಕಿ", "Find"),
    "not_found": ("ಈ ಸಂಖ್ಯೆ ಸಿಗಲಿಲ್ಲ", "Number not found"),
    "bad_input": ("ದಯವಿಟ್ಟು ಎಲ್ಲಾ ವಿವರ ಸರಿಯಾಗಿ ತುಂಬಿ (ಫೋನ್ 10 ಅಂಕೆ, ಒಪ್ಪಿಗೆ ಅಗತ್ಯ)",
                  "Please fill every field correctly (10-digit phone, consent required)"),
    "registered": ("ನೋಂದಣಿ ಯಶಸ್ವಿ!", "Registered!"),
    "posted": ("ಕೆಲಸ ಪೋಸ್ಟ್ ಆಯಿತು!", "Job posted!"),
    "contact": ("ಸಂಪರ್ಕ ವಿವರ", "Contact details"),
    "feedback": ("ಅಭಿಪ್ರಾಯ ನೀಡಿ", "Give feedback"),
    "feedback_ph": ("ನಿಮ್ಮ ಅಭಿಪ್ರಾಯ ಬರೆಯಿರಿ", "Write your feedback"),
    "thanks": ("ಧನ್ಯವಾದಗಳು!", "Thank you!"),
    "open_form": ("Google Form ತೆರೆಯಿರಿ", "Open Google Form"),
    "admin": ("ನಿರ್ವಾಹಕ", "Admin"),
    "poster": ("QR ಪೋಸ್ಟರ್", "QR poster"),
    "scan": ("ಸ್ಕ್ಯಾನ್ ಮಾಡಿ, ಕೆಲಸ ಹುಡುಕಿ", "Scan to find work"),
    "workers": ("ಕೆಲಸಗಾರರು", "Workers"),
    "employers": ("ಉದ್ಯೋಗದಾತರು", "Employers"),
    "jobs_open": ("ತೆರೆದ ಕೆಲಸಗಳು", "Open jobs"),
    "jobs_closed": ("ಮುಚ್ಚಿದ ಕೆಲಸಗಳು", "Closed jobs"),
    "matches": ("ಸಂಪರ್ಕಗಳು (ಹೊಂದಾಣಿಕೆ)", "Contacts made (matches)"),
    "feedbacks": ("ಅಭಿಪ್ರಾಯಗಳು", "Feedback"),
}
DAYS = [("ಸೋಮ", "Mon"), ("ಮಂಗಳ", "Tue"), ("ಬುಧ", "Wed"), ("ಗುರು", "Thu"),
        ("ಶುಕ್ರ", "Fri"), ("ಶನಿ", "Sat"), ("ಭಾನು", "Sun")]


def lang():
    return session.get("lang", "kn")


@app.context_processor
def helpers():
    i = 0 if lang() == "kn" else 1

    def t(key):
        return TEXT[key][i]

    def tr(row, base="name"):  # pick Kannada or English column
        return row[f"{base}_kn"] if lang() == "kn" else row[f"{base}_en"]

    def day_names(csv):
        return ", ".join(DAYS[int(d)][i] for d in csv.split(",") if d != "")

    return dict(t=t, tr=tr, lang=lang(), DAYS=[d[i] for d in DAYS],
                day_names=day_names, feedback_url=FEEDBACK_URL,
                shift_name=lambda s: TEXT[s][i])


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DB"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()


def init_db():
    conn = sqlite3.connect(app.config["DB"])
    dbmod.init(conn, demo=os.environ.get("KELASA_DEMO", "1") == "1")
    conn.close()


def lookups():
    d = get_db()
    return (d.execute("SELECT * FROM skills").fetchall(),
            d.execute("SELECT * FROM localities").fetchall())


def valid_phone(p):
    return bool(re.fullmatch(r"[6-9]\d{9}", p or ""))


JOB_Q = """SELECT j.*, e.shop_name, e.phone, s.name_en AS skill_en, s.name_kn AS skill_kn,
           s.icon, l.name_en AS loc_en, l.name_kn AS loc_kn
           FROM jobs j JOIN employers e ON e.id=j.employer_id
           JOIN skills s ON s.id=j.skill_id JOIN localities l ON l.id=j.locality_id"""
WORKER_Q = """SELECT w.*, s.name_en AS skill_en, s.name_kn AS skill_kn, s.icon,
              l.name_en AS loc_en, l.name_kn AS loc_kn
              FROM workers w JOIN skills s ON s.id=w.skill_id
              JOIN localities l ON l.id=w.locality_id"""


# ---------------------------------------------------------------- screens
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/lang/<code>")
def set_lang(code):
    session["lang"] = "en" if code == "en" else "kn"
    return redirect(request.referrer or url_for("home"))


@app.route("/lookup", methods=["POST"])
def lookup():
    phone = request.form.get("phone", "").strip()
    d = get_db()
    w = d.execute("SELECT id FROM workers WHERE phone=? ORDER BY id DESC", (phone,)).fetchone()
    if w:
        return redirect(url_for("worker_jobs", wid=w["id"]))
    j = d.execute("SELECT j.id FROM jobs j JOIN employers e ON e.id=j.employer_id "
                  "WHERE e.phone=? ORDER BY j.id DESC", (phone,)).fetchone()
    if j:
        return redirect(url_for("job_workers", jid=j["id"]))
    return render_template("home.html", not_found=True)


@app.route("/worker/new", methods=["GET", "POST"])
def worker_new():
    skills, locs = lookups()
    if request.method == "POST":
        f = request.form
        days = sorted(set(f.getlist("days")))
        ok = (f.get("name", "").strip() and valid_phone(f.get("phone", "").strip())
              and f.get("skill") and days and f.get("shift") in ("morning", "afternoon", "full")
              and f.get("locality") and f.get("consent"))
        if ok:
            cur = get_db().execute(
                "INSERT INTO workers(name,phone,skill_id,days,shift,locality_id,consent)"
                " VALUES (?,?,?,?,?,?,1)",
                (f["name"].strip(), f["phone"].strip(), int(f["skill"]), ",".join(days),
                 f["shift"], int(f["locality"])))
            get_db().commit()
            return redirect(url_for("worker_jobs", wid=cur.lastrowid, new=1))
        return render_template("worker_form.html", skills=skills, locs=locs, error=True, f=f)
    return render_template("worker_form.html", skills=skills, locs=locs, error=False, f={})


@app.route("/employer/new", methods=["GET", "POST"])
def employer_new():
    skills, locs = lookups()
    if request.method == "POST":
        f = request.form
        try:
            n, wage, hrs = int(f["num_workers"]), int(f["wage"]), int(f["hours"])
            date.fromisoformat(f["job_date"])
            ok = (f.get("shop", "").strip() and valid_phone(f.get("phone", "").strip())
                  and f.get("skill") and f.get("locality") and n > 0 and wage > 0 and 0 < hrs <= 16
                  and f.get("shift") in ("morning", "afternoon", "full"))
        except (KeyError, ValueError):
            ok = False
        if ok:
            d = get_db()
            e = d.execute("INSERT INTO employers(shop_name,phone,locality_id) VALUES (?,?,?)",
                          (f["shop"].strip(), f["phone"].strip(), int(f["locality"])))
            j = d.execute(
                "INSERT INTO jobs(employer_id,skill_id,num_workers,wage,hours,shift,locality_id,job_date)"
                " VALUES (?,?,?,?,?,?,?,?)",
                (e.lastrowid, int(f["skill"]), n, wage, hrs, f["shift"], int(f["locality"]),
                 f["job_date"]))
            d.commit()
            return redirect(url_for("job_workers", jid=j.lastrowid, new=1))
        return render_template("employer_form.html", skills=skills, locs=locs, error=True,
                               f=f, today=date.today().isoformat())
    return render_template("employer_form.html", skills=skills, locs=locs, error=False,
                           f={}, today=date.today().isoformat())


@app.route("/worker/<int:wid>/jobs")
def worker_jobs(wid):
    d = get_db()
    w = d.execute(WORKER_Q + " WHERE w.id=?", (wid,)).fetchone() or abort(404)
    jobs = d.execute(JOB_Q + " WHERE j.status='open' AND j.job_date>=? AND j.skill_id=?",
                     (date.today().isoformat(), w["skill_id"])).fetchall()
    return render_template("results.html", mode="worker", me=w, results=rank_jobs(w, jobs),
                           new=request.args.get("new"))


@app.route("/job/<int:jid>/workers")
def job_workers(jid):
    d = get_db()
    j = d.execute(JOB_Q + " WHERE j.id=?", (jid,)).fetchone() or abort(404)
    workers = d.execute(WORKER_Q + " WHERE w.skill_id=? AND w.consent=1",
                        (j["skill_id"],)).fetchall()
    return render_template("results.html", mode="employer", me=j, results=rank_workers(j, workers),
                           new=request.args.get("new"))


@app.route("/job/<int:jid>/close", methods=["POST"])
def job_close(jid):
    d = get_db()
    d.execute("UPDATE jobs SET status='closed' WHERE id=?", (jid,))
    d.commit()
    return redirect(url_for("job_workers", jid=jid))


@app.route("/contact/employer/<int:jid>/<int:wid>")
def contact_employer(jid, wid):
    """Worker taps 'Show contact' on a job: show shop name, skill and phone."""
    d = get_db()
    j = d.execute(JOB_Q + " WHERE j.id=?", (jid,)).fetchone() or abort(404)
    d.execute("INSERT INTO matches(worker_id,job_id) VALUES (?,?)", (wid, jid))
    d.commit()
    return render_template("contact.html", title=j["shop_name"], row=j, phone=j["phone"],
                           back=url_for("worker_jobs", wid=wid))


@app.route("/contact/worker/<int:wid>/<int:jid>")
def contact_worker(wid, jid):
    """Employer taps 'Show contact' on a worker: only if the worker consented."""
    d = get_db()
    w = d.execute(WORKER_Q + " WHERE w.id=?", (wid,)).fetchone() or abort(404)
    if w["consent"] != 1:
        abort(403)
    d.execute("INSERT INTO matches(worker_id,job_id) VALUES (?,?)", (wid, jid))
    d.commit()
    return render_template("contact.html", title=w["name"], row=w, phone=w["phone"],
                           back=url_for("job_workers", jid=jid))


@app.route("/admin")
def admin():
    d = get_db()
    c = lambda q: d.execute(q).fetchone()[0]
    stats = [("workers", c("SELECT COUNT(*) FROM workers")),
             ("employers", c("SELECT COUNT(*) FROM employers")),
             ("jobs_open", c("SELECT COUNT(*) FROM jobs WHERE status='open'")),
             ("jobs_closed", c("SELECT COUNT(*) FROM jobs WHERE status='closed'")),
             ("matches", c("SELECT COUNT(*) FROM matches")),
             ("feedbacks", c("SELECT COUNT(*) FROM feedback"))]
    return render_template("admin.html", stats=stats)


@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    sent = False
    if request.method == "POST" and request.form.get("message", "").strip():
        get_db().execute("INSERT INTO feedback(message) VALUES (?)",
                         (request.form["message"].strip()[:500],))
        get_db().commit()
        sent = True
    return render_template("feedback.html", sent=sent)


@app.route("/poster")
def poster():
    return render_template("poster.html", site=request.url_root)


@app.route("/qr.png")
def qr_png():
    try:
        import qrcode
    except ImportError:
        abort(404)
    buf = io.BytesIO()
    qrcode.make(request.url_root).save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
