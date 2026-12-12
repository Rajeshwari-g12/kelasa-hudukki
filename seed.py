"""Demo dataset: 20 workers, 9 employers/jobs (matches Week 9)."""
from datetime import date, timedelta

WORKER_NAMES = [
    "Ramesh", "Suresh", "Manjunath", "Basavaraj", "Lakshmi", "Savitha",
    "Mahesh", "Kumar", "Shivu", "Nagaraj", "Gowramma", "Rajesh", "Venkatesh",
    "Hanumanthappa", "Shankar", "Anitha", "Prakash", "Mohan", "Yellamma", "Kiran",
]
SHOPS = [
    "Sri Lakshmi Traders", "Ganesh Provision Store", "Balaji Hardware",
    "Mysore Vegetable Mart", "Annapurna Hotel", "City Construction Works",
    "Kamakshi Textiles", "Fresh Fruit Corner", "Sai Packers",
]
JOB_SKILLS = [1, 2, 5, 4, 3, 5, 1, 4, 2]  # skill ids (loader=1 ... construction=5)
SHIFTS = ["morning", "afternoon", "full"]
DAY_SETS = ["0,1,2,3,4,5", "0,2,4,6", "1,3,5", "0,1,2,3,4,5,6", "5,6", "0,1,2"]


def load_demo(conn):
    for i, name in enumerate(WORKER_NAMES):
        conn.execute(
            "INSERT INTO workers(name,phone,skill_id,days,shift,locality_id,consent)"
            " VALUES (?,?,?,?,?,?,1)",
            (name, f"98450{10000 + i * 137:05d}", i % 5 + 1, DAY_SETS[i % 6],
             SHIFTS[i % 3], i % 6 + 1))
    today = date.today()
    for i, shop in enumerate(SHOPS):
        cur = conn.execute(
            "INSERT INTO employers(shop_name,phone,locality_id) VALUES (?,?,?)",
            (shop, f"90360{20000 + i * 211:05d}", i % 6 + 1))
        conn.execute(
            "INSERT INTO jobs(employer_id,skill_id,num_workers,wage,hours,shift,"
            "locality_id,job_date) VALUES (?,?,?,?,?,?,?,?)",
            (cur.lastrowid, JOB_SKILLS[i], i % 3 + 1, 500 + (i % 4) * 50, 6 + (i % 3) * 2,
             SHIFTS[(i + 1) % 3], i % 6 + 1, (today + timedelta(days=i % 7 + 1)).isoformat()))
    conn.commit()
