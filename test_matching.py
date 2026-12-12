"""Week 8 test cases T1-T6. Run: pytest -v"""
import os
import sqlite3
import tempfile

import pytest

from matching import rank_jobs, rank_workers


def worker(**kw):
    base = dict(id=1, skill_id=1, days="0,1,2,3,4,5,6", shift="full", locality_id=1, consent=1)
    base.update(kw)
    return base


def job(**kw):
    base = dict(id=1, skill_id=1, job_date="2026-12-14", shift="full", locality_id=1, wage=500)  # Monday
    base.update(kw)
    return base


def test_T1_skill_must_match():
    assert rank_jobs(worker(), [job(skill_id=2)]) == []


def test_T2_perfect_match_scores_100():
    assert rank_jobs(worker(), [job()])[0]["pct"] == 100


def test_T3_different_locality_scores_60():
    assert rank_jobs(worker(), [job(locality_id=2)])[0]["pct"] == 60


def test_T4_wage_breaks_ties():
    r = rank_jobs(worker(), [job(id=1, wage=500), job(id=2, wage=700)])
    assert [x["job"]["id"] for x in r] == [2, 1]


def test_T5_higher_score_beats_higher_wage():
    r = rank_jobs(worker(), [job(id=1, wage=900, locality_id=2), job(id=2, wage=400)])
    assert r[0]["job"]["id"] == 2


def test_T6_no_consent_hidden_from_employers():
    assert rank_workers(job(), [worker(consent=0)]) == []


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.environ["KELASA_DB"] = path
    import app as appmod
    appmod.app.config.update(DB=path, TESTING=True)
    appmod.init_db()
    yield appmod.app.test_client()
    os.remove(path)


def test_demo_data_and_pages(client):
    c = sqlite3.connect(client.application.config["DB"])
    assert c.execute("SELECT COUNT(*) FROM workers").fetchone()[0] == 20
    assert c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 9
    for url in ["/", "/worker/new", "/employer/new", "/worker/1/jobs", "/job/1/workers",
                "/contact/employer/1/1", "/contact/worker/1/1", "/admin", "/feedback", "/poster"]:
        assert client.get(url).status_code == 200, url
