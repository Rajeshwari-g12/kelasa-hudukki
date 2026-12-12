# ಕೆಲಸ ಹುಡುಕಿ / Kelasa Hudukki

Mobile-friendly job portal for daily-wage workers. Flask + SQLite, Kannada and English labels.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 (on your phone: http://YOUR-LAPTOP-IP:5000, same Wi-Fi).
First start creates `kelasa.db` with 20 demo workers and 9 demo jobs.

Optional: `FEEDBACK_URL="https://forms.gle/..." python app.py` adds your Google Form button.
Set `KELASA_DEMO=0` to start with an empty database.

## Screens
1. Home (two big buttons, language toggle)
2. Worker registration (icons, days, shift, locality, consent)
3. Employer posting (+ close job)
4. Matching results (match badge, wage, hours, Show contact)
5. Contact (name, skill, phone, Call / WhatsApp)

Extras: `/admin` (counts), `/poster` (QR code), `/feedback`.

## Matching rule (Week 9) - see `matching.py`
Skill must match, then Score = 60 x A + 40 x L, then higher wage.
A = 0.5 (day available) + 0.5 (shift compatible); L = 1 if same locality else 0.
Workers appear to employers only if they gave consent.

## Database tables
workers, employers, jobs, skills, localities, matches, feedback

## Tests (Week 8 T1-T6)
```bash
pytest -v
```

## Push to GitHub
```bash
git init
git add .
git commit -m "Kelasa Hudukki prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git push -u origin main
```
