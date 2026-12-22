"""Build the synthetic, anonymized replication database.

No production record is copied: every row is generated from a fixed seed. Only
public reference lists (voivodeships, Polish city names, contest editions, course
stage names) and the categorical value domains used by the application
(project types, moderation statuses, SSO providers, roles) are reproduced, so
that the schema debt and the semantic traps of the study tasks remain:

- ongoing / completed projects: active flag, completion timestamp and the
  redundant project_completed flag, project types other than 'project';
- contest editions: the legacy projects.project_edition column agrees with the
  date-derived edition only for a minority of completed projects;
- schools: projects.school_id is empty for projects created before 2020, while
  project_data.school_id is always filled;
- students' city: users.user_city is mostly empty and, when filled, often
  differs from the school's city;
- Facebook login: the legacy users.user_id_fb column overlaps only partly with
  the user_sso table, and users may have several SSO providers;
- project stages: several entries per stage (edit/confirm/review) and a
  stage_current flag, so first entry, last entry and current stage differ;
- membership, supervision, partner programmes: inactive members, waiting or
  rejected moderation, inactive programme links;
- notifications: seen (notification_saw) vs read (notification_viewed_at);
- quizzes: untaken quizzes with NULL quiz_passed, inactive courses;
- point types: most types inactive.

Usage:
    python tools/synthetic_db/generate.py [--host 127.0.0.1] [--port 8212] [--user root]
                                    [--database zwzt_synth] [--seed 2026]
The password is read from the SYNTH_DB_PASSWORD environment variable.
"""
import argparse
import datetime as dt
import json
import os
import random
import re
import sys
from pathlib import Path

import pymysql

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from schema_info import parse  # noqa: E402
import reference as ref  # noqa: E402

SQL_MODE = ("ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,"
            "ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION")


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.schema = parse()
        self.rows = {}          # table -> list of dicts
        self.seq = {}

    # ------------------------------------------------------------------ helpers
    def add(self, table, **row):
        self.rows.setdefault(table, []).append(row)
        return row

    def next_id(self, table):
        self.seq[table] = self.seq.get(table, 0) + 1
        return self.seq[table]

    def chance(self, p):
        return self.r.random() < p

    def pick(self, items, weights=None):
        return self.r.choices(items, weights=weights)[0]

    def dt_between(self, a, b):
        span = int((b - a).total_seconds())
        return a + dt.timedelta(seconds=self.r.randint(0, max(span, 1)))

    def token(self, n=24):
        return "".join(self.r.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))

    # ------------------------------------------------------------- reference data
    def reference(self):
        for vid, name in ref.VOIVODESHIPS:
            self.add("voivodeships", voivodeship_id=vid, voivodeship_name=name)
        for i, (name, vid) in enumerate(ref.CITIES, 1):
            self.add("city", city_id=i, city_name=name, voivodeship_id=vid, city_type=None,
                     city_lat=None, city_lon=None)
        for i, name in enumerate(ref.FAQ_CATEGORIES, 1):
            self.add("faq_category", category_id=i, category_name=name)
        fid = 0
        for cat, count in ref.FAQ_COUNTS.items():
            for k in range(count):
                fid += 1
                self.add("faq", faq_id=fid, faq_title=f"Pytanie {fid}", faq_desc=f"Odpowiedź na pytanie {fid}.",
                         faq_category_id=cat)
        for i, name in enumerate(["project", "ambassador", "mentor", "leader"], 1):
            self.add("course_base_type", base_type_id=i, base_type_name=name, base_type_limit=1)
        self.add("course_category", category_id=1, category_name="Kursy")
        for c in ref.COURSES:
            self.add("course", course_id=c["id"], course_category_id=1, course_name=c["name"],
                     course_name_slug=re.sub(r"[^a-z0-9]+", "-", c["name"].lower()).strip("-"),
                     course_level=1, course_active=c["active"], course_base=c["base"],
                     course_base_type=c["type"], course_required=0, course_has_quiz=1,
                     course_quiz_required=0, course_quiz_required_result="0", course_order=c["id"])
            for sid, sname, slug in c["stages"]:
                self.add("course_stage", stage_id=sid, course_id=c["id"], stage_name=sname, course_name_slug=slug,
                         stage_desc=f"Etap {sname}.", stage_need_confirmation=1, stage_editable_stages="[]",
                         stage_card_configuration="{}", stage_has_quiz=1, stage_has_articles=0,
                         stage_quiz_question_count=5)
        for i, (name, active) in enumerate(ref.TOPICS, 1):
            self.add("project_topic", topic_id=i, topic_name=name, topic_active=active)
        for i, name in enumerate(["Wydarzenie", "Kampania", "Warsztaty", "Inne"], 1):
            self.add("project_format", format_id=i, format_name=name, format_active=1)
        for eid, start, end, current in ref.EDITIONS:
            self.add("editions", id=eid, start_date=start, end_date=end, current=current)
        pid = 0
        for level, level_int, edition, count in ref.PRIZES:
            for _ in range(count):
                pid += 1
                self.add("prizes", prize_id=pid, prize_level=level, prize_level_int=level_int,
                         prize_desc=f"{level}.", prize_icon="wolf.svg", prize_edition=edition)
        for cid, name in ref.CERTIFICATES:
            self.add("certificates", certificate_id=cid, certificate_name=name)
        for cat in ref.POINT_CATEGORIES:
            self.add("points_categories", category_id=cat[0], category_name=cat[1], category_type=cat[2],
                     base_type=cat[3], image=None)
        tid = 0
        for category, active, course, count in ref.POINT_TYPES:
            for _ in range(count):
                tid += 1
                self.add("points_types", type_id=tid, type_name=f"Typ punktów {tid}", type_unit_value="1",
                         type_category_id=category, type_badge_name=f"Odznaka {tid}", type_badge_desc="-",
                         type_badge_img="badge.svg", type_calculation_variant="sum", course_id=course,
                         type_active=active)
        for i, name in enumerate(ref.E_LEARNINGS, 1):
            self.add("e_learnings", id=i, name=name, description=f"Kurs e-learningowy: {name}.", icon="icon.svg",
                     benefit="-", time="2h", image_link="img.png")
        for pid_, name in ref.PARTNERS:
            self.add("partners", id=pid_, name=name, logo="logo.png", list_image="list.png", rules="rules.pdf",
                     facebook_link="", color="#000000", description=f"Program partnerski {name}.",
                     deadline=dt.date(2026, 6, 30), disable_enrollment=0, show_on_list=1, enable_on_list=1,
                     profits="[]", header="{}", offer="[]", role="[]", how_to_join="[]", faq="[]",
                     additional_form="", logo_alt_text="", list_image_alt_text="")

    # -------------------------------------------------------------------- schools
    def schools(self, n=420):
        cities = self.rows["city"]
        for sid in range(1, n + 1):
            if self.chance(0.85):
                c = self.pick(cities)
                city, voiv = c["city_name"], c["voivodeship_id"]
                if voiv == "00":
                    voiv = "14"
            else:  # a town that is not in the city table
                city = f"{self.pick(ref.TOWN_PREFIXES)} {self.pick(ref.TOWN_SUFFIXES)}"
                voiv = self.pick([v for v, _ in ref.VOIVODESHIPS if v != "00"])
            kind = self.pick(["Szkoła Podstawowa", "Liceum Ogólnokształcące", "Technikum", "Zespół Szkół"],
                             [4, 3, 2, 1])
            self.add("schools", school_id=sid, school_name=f"{kind} nr {self.r.randint(1, 60)} w {city}",
                     school_active=1 if self.chance(0.95) else 0, school_city=city,
                     school_voivodeship_code=voiv, type_for_analytics=kind)

    # ---------------------------------------------------------------------- users
    def users(self, n=5200):
        schools = self.rows["schools"]
        cities = [c["city_name"] for c in self.rows["city"]]
        fb_users = []
        for uid in range(1, n + 1):
            r = self.r.random()
            if r < 0.84:
                kind = "student"
            elif r < 0.995:
                kind = "teacher"
            else:
                kind = "staff"
            teacher = kind == "teacher"
            if teacher:
                roles = self.pick([["ROLE_USER", "ROLE_TEACHER"], ["ROLE_TEACHER", "ROLE_USER"],
                                   ["ROLE_USER", "ROLE_TEACHER", "ROLE_TEACHER_TRAINED"]], [5, 2, 2])
            elif kind == "staff":
                roles = ["ROLE_USER", self.pick(["ROLE_BACK_OFFICE_ADMIN", "ROLE_OPERATIONS_SUPPORTER"])]
            else:
                roles = ["ROLE_USER"]
            school = self.pick(schools) if (kind != "staff" and self.chance(0.9)) else None
            created = self.dt_between(dt.datetime(2015, 3, 1), dt.datetime(2026, 11, 30))
            user_city = None
            if kind == "student" and self.chance(0.08):
                user_city = school["school_city"] if (school and self.chance(0.4)) else self.pick(cities)
            elif teacher and self.chance(0.3):
                user_city = self.pick(cities)
            fb = None
            if not teacher and created < dt.datetime(2020, 1, 1) and self.chance(0.35):
                fb = str(10 ** 15 + uid * 7919)
                fb_users.append(uid)
            first = self.pick(ref.FIRST_NAMES)
            last = self.pick(ref.LAST_NAMES)
            self.add("users", user_id=uid, user_id_fb=fb, user_name=first, user_surname=last,
                     user_email=f"user{uid}@example.org", user_city=user_city,
                     user_accept_1=1, user_accept_2=1, user_accept_5=1 if self.chance(0.6) else 0,
                     user_active=1 if self.chance(0.88) else 0, user_created_at=created,
                     user_school_id=school["school_id"] if school else None,
                     user_registered_at=created if self.chance(0.95) else None,
                     user_roles=json.dumps(roles), user_is_moderator=1 if kind == "staff" else 0,
                     user_visible=1 if self.chance(0.97) else 0, g_is_teacher=1 if teacher else 0,
                     _kind=kind)
            if teacher:
                self.add("teachers", id=uid, internal_id=self.token(26).upper(),
                         business_economy_teacher=1 if self.chance(0.2) else 0, subject_taught=None)
        # SSO: Facebook only partly overlaps with the legacy user_id_fb column
        sid = 0
        for u in self.rows["users"]:
            providers = []
            if u["user_id_fb"] and self.chance(0.45):
                providers.append("facebook")
            elif not u["user_id_fb"] and self.chance(0.12):
                providers.append("facebook")
            if self.chance(0.18):
                providers.append("google")
            if u["g_is_teacher"] and not u["user_active"]:
                providers = [p for p in providers if p != "facebook"]
            for p in providers:
                sid += 1
                self.add("user_sso", id=sid, user_id=u["user_id"], provider=p, token=self.token(40),
                         created_at=self.dt_between(u["user_created_at"], dt.datetime(2026, 12, 1)))

    def users_of(self, kind, active=None):
        return [u for u in self.rows["users"] if u["_kind"] == kind and (active is None or u["user_active"] == active)]

    # -------------------------------------------------------------- notifications
    def notifications(self, n=16000):
        users = self.rows["users"]
        teachers = set(u["user_id"] for u in self.users_of("teacher"))
        for nid in range(1, n + 1):
            u = self.pick(users)
            created = self.dt_between(dt.datetime(2019, 1, 1), dt.datetime(2026, 12, 1))
            ntype = "notification" if self.chance(0.985) else None
            if u["user_id"] in teachers:
                saw, viewed = (1, self.chance(0.01)) if self.chance(0.5) else (0, False)
            else:
                r = self.r.random()
                saw, viewed = (0, False) if r < 0.47 else (1, False) if r < 0.80 else (1, True) if r < 0.995 else (0, True)
            self.add("notifications", notification_id=nid, user_id=u["user_id"],
                     notification_text="Masz nowe powiadomienie.", notification_created_at=created,
                     notification_viewed_at=created + dt.timedelta(hours=self.r.randint(1, 400)) if viewed else None,
                     notification_type=ntype, notification_saw=saw)

    # ------------------------------------------------------------------- projects
    def edition_of(self, when):
        for eid, start, end, _ in ref.EDITIONS:
            if start <= when <= end:
                return eid
        return None

    def projects(self, n=3600):
        students = self.users_of("student")
        teachers = self.users_of("teacher")
        schools = self.rows["schools"]
        topics = self.rows["project_topic"]
        active_topics = [t for t in topics if t["topic_active"]]
        edition_ids = [e[0] for e in ref.EDITIONS]
        for pid in range(1, n + 1):
            ptype = self.pick(["project", "ambassador", "mentor", "leader"], [880, 50, 60, 4])
            created = self.dt_between(dt.datetime(2015, 4, 1), dt.datetime(2026, 11, 1))
            if ptype == "project":
                state = self.pick(["ongoing", "completed", "abandoned"], [40, 33, 27])
            else:
                state = self.pick(["ongoing", "completed", "abandoned"], [10, 75, 15])
            active = 0 if state == "abandoned" else (1 if self.chance(0.97) else 0)
            if ptype != "project" and state == "ongoing":
                active = 0
            completed_at = None
            if state == "completed":
                completed_at = min(created + dt.timedelta(days=self.r.randint(60, 330),
                                                          seconds=self.r.randint(0, 86399)),
                                   dt.datetime(2026, 12, 15))
            if state == "ongoing" and created < dt.datetime(2025, 4, 16) and self.chance(0.7):
                created = self.dt_between(dt.datetime(2025, 4, 16), dt.datetime(2026, 11, 1))
            completed_flag = 1 if completed_at else 0
            if completed_at is None and ptype == "project" and not active and self.chance(0.004):
                completed_flag = 1          # inconsistent legacy flag (inactive projects only)
            owner = self.pick(students)
            school = None
            if created >= dt.datetime(2020, 1, 1) or self.chance(0.03):
                school = self.pick(schools)["school_id"]
            data_school = school or self.pick(schools)["school_id"]
            # legacy edition column: right for a minority of completed projects
            true_ed = self.edition_of(completed_at) if completed_at else None
            if true_ed and self.chance(0.31):
                edition = true_ed
            else:
                edition = self.pick([None, "", self.pick(edition_ids), self.edition_of(created)], [3, 1, 4, 3])
            topic = self.pick(active_topics if (active and not completed_at) else topics)["topic_id"]
            if active and not completed_at and ptype == "project" and self.chance(0.2):
                topic = None            # ongoing projects whose topic is not chosen yet
            p = self.add("projects", project_id=pid, project_owner_user_id=owner["user_id"],
                         project_name=f"Projekt {pid}", project_name_slug=f"projekt-{pid}",
                         project_active=active, project_visible=1 if self.chance(0.95) else 0,
                         project_type=ptype, project_created_at=created, project_completed=completed_flag,
                         project_completed_at=completed_at, project_invitation_key=self.token(16),
                         project_competition=1 if self.chance(0.3) else 0, project_topic=topic,
                         project_format=self.r.randint(1, 4), school_id=school, project_edition=edition,
                         project_started_at=created, project_points=round(self.r.uniform(0, 300), 1),
                         _state=state)
            self.add("project_data", project_id=pid, school_id=data_school, project_topic=topic,
                     project_format=p["project_format"], project_name=p["project_name"],
                     project_beneficiary=self.maybe_int(5, 900), project_budget=self.maybe_int(0, 25000),
                     project_media_articles_execution=self.maybe_int(0, 30),
                     project_communication_reach=self.maybe_int(10, 50000),
                     project_beneficiary_planning=self.maybe_int(5, 900),
                     project_budget_planning=self.maybe_int(0, 25000),
                     project_media_articles_planning=self.maybe_int(0, 30),
                     project_communication_reach_planning=self.maybe_int(10, 50000))
            self.members(p, owner, students)
            if ptype == "project":
                self.keepers(p, teachers)
                self.stages(p)
                self.partners_of(p)
            elif active and completed_at and self.chance(0.02):
                self.stages(p)          # a few non-project programmes also record stages
            if completed_at and self.chance(0.22):
                for _ in range(self.pick([1, 1, 1, 2])):
                    self.add("projects_prizes", project_prize_id=self.next_id("projects_prizes"),
                             project_prize_created_at=completed_at + dt.timedelta(days=self.r.randint(1, 40)),
                             project_id=pid, prize_id=self.r.randint(1, len(self.rows["prizes"])))
            self.points(p)

    def maybe_int(self, a, b, p_null=0.06):
        return None if self.chance(p_null) else self.r.randint(a, b)

    def members(self, p, owner, students):
        course = {"project": self.pick([c["id"] for c in ref.COURSES if c["type"] == "project"]),
                  "ambassador": 101, "leader": 102, "mentor": 110}[p["project_type"]]
        others = self.r.sample(students, self.r.randint(0 if p["project_type"] != "project" else 1, 5))
        e = dict((x[0], x) for x in ref.EDITIONS)["2023/2024"]
        frozen = (not p["project_active"] and p["project_completed_at"] is not None
                  and e[1] <= p["project_completed_at"] <= e[2] + dt.timedelta(days=1))
        for i, u in enumerate([owner] + [o for o in others if o is not owner]):
            active = 1 if (i == 0 or self.chance(0.82)) else 0
            if frozen:
                active = 0
            pcid = self.next_id("project_course")
            self.add("project_course", project_course_id=pcid, project_id=p["project_id"], user_id=u["user_id"],
                     course_id=course, course_status=1, member_active=active, course_primary=1 if i == 0 else 0,
                     member_created_at=p["project_created_at"] + dt.timedelta(days=self.r.randint(0, 20)),
                     course_finished_at=p["project_completed_at"] if active else None)
            self.quizzes(p, u, course)

    def quizzes(self, p, u, course):
        if course not in ref.QUIZ_COURSES:
            return
        stages = [s["stage_id"] for s in self.rows["course_stage"] if s["course_id"] == course]
        for sid in stages:
            if not self.chance(0.6):
                continue
            created = p["project_created_at"] + dt.timedelta(days=self.r.randint(1, 120))
            taken = self.chance(0.97)
            passed = (1 if self.chance(0.6) else 0) if taken else None
            self.add("quiz", quiz_id=self.next_id("quiz"), user_id=u["user_id"], project_id=p["project_id"],
                     stage_id=sid, course_id=course, quiz_created_at=created,
                     quiz_result=self.r.randint(0, 100) if taken else None,
                     quiz_taken_on=created + dt.timedelta(minutes=self.r.randint(5, 600)) if taken else None,
                     quiz_passed=passed)

    def keepers(self, p, teachers):
        if not self.chance(0.62):
            return
        for t in self.r.sample(teachers, self.pick([1, 1, 1, 2])):
            self.add("projects_keepers", id=self.next_id("projects_keepers"), teacher_id=t["user_id"],
                     project_id=p["project_id"], created_at=p["project_created_at"] + dt.timedelta(days=self.r.randint(0, 30)),
                     moderation_status=self.pick(["accepted", "waiting", "rejected"], [86, 10, 4]))

    def partners_of(self, p):
        if not self.chance(0.35):
            return
        for partner in self.r.sample(self.rows["partners"], self.pick([1, 1, 2])):
            status, active = self.pick([("accepted", 1), ("rejected", 1), ("accepted", 0), ("waiting", 0),
                                        ("rejected", 0), ("waiting", 1)], [50, 40, 4, 3, 2, 1])
            if partner["id"] in self.dormant_partners() and (status, active) == ("accepted", 1):
                status, active = self.pick([("rejected", 1), ("accepted", 0), ("waiting", 0)])
            when = p["project_created_at"] + dt.timedelta(days=self.r.randint(0, 60))
            for _ in range(2 if (status, active) == ("accepted", 1) and self.chance(0.01) else 1):
                self.add("project_partners", id=self.next_id("project_partners"), project_id=p["project_id"],
                         partner_id=partner["id"], reg_perm=1, active=active, created_at=when, updated_at=when,
                         moderation_status=status)

    def dormant_partners(self):
        """A few programmes without any accepted, active project (they appear with 0 in outer joins)."""
        return {p["id"] for p in self.rows["partners"][-6:-1]}

    def stages(self, p):
        # stage entries follow progress; each stage may be entered several times
        state = p["_state"]
        last = {"ongoing": self.r.randint(1, 3), "completed": 4, "abandoned": self.r.randint(1, 3)}[state]
        t = p["project_created_at"]
        entries = []
        for sid in range(1, last + 1):
            for k in range(self.pick([1, 1, 2, 2, 3])):
                t = t + dt.timedelta(days=self.r.randint(1, 40), seconds=self.r.randint(0, 86399))
                status = self.pick(["edit", "confirm", "review"], [5, 4, 1])
                entries.append((sid, t, status))
                if sid in (2, 3) and self.chance(0.2):
                    entries.append((sid, t, "edit"))   # same timestamp recorded twice
            # a later re-entry into an earlier stage (another form context)
            if sid >= 2 and self.chance(0.15):
                t = t + dt.timedelta(days=self.r.randint(1, 10), seconds=self.r.randint(0, 86399))
                entries.append((sid - 1, t, "edit"))
        current_row = max(range(len(entries)), key=lambda i: (entries[i][0], entries[i][1])) if entries else None
        if self.chance(0.1) and entries:
            current_row = self.r.randrange(len(entries))   # stale current flag
        for i, (sid, when, status) in enumerate(entries):
            self.add("projects_stage", project_stage_id=self.next_id("projects_stage"), project_id=p["project_id"],
                     stage_id=sid, stage_created_at=when, stage_current=1 if i == current_row else 0,
                     stage_status=status, stage_created_by=p["project_owner_user_id"], stage_creator_role="owner")

    def points(self, p):
        if p["project_type"] != "project":
            # non-project programmes earn points too (mostly in their own categories)
            if not (p["project_active"] and p["project_completed_at"] and self.chance(0.3)):
                return
        elif not self.chance(0.75):
            return
        types = self.rows["points_types"]
        for _ in range(self.r.randint(1, 8)):
            t = self.pick(types)
            self.add("points_projects", point_id=self.next_id("points_projects"), project_id=p["project_id"],
                     point_value=round(self.r.uniform(1, 50), 2) if self.chance(0.7) else float(self.r.randint(1, 20)),
                     point_created_at=p["project_created_at"] + dt.timedelta(days=self.r.randint(1, 200)),
                     point_type_id=t["type_id"], point_units=self.r.randint(1, 10), point_level=1)

    def fix_partners(self):
        """Every partner with an accepted, active link has an active project of type 'project'."""
        good = {p["project_id"] for p in self.rows["projects"] if p["project_active"] and p["project_type"] == "project"}
        links = [l for l in self.rows["project_partners"] if l["active"] and l["moderation_status"] == "accepted"]
        ok = {l["partner_id"] for l in links if l["project_id"] in good}
        candidates = sorted(good)
        for partner in sorted({l["partner_id"] for l in links} - ok):
            pid = self.pick(candidates)
            when = dict((p["project_id"], p) for p in self.rows["projects"])[pid]["project_created_at"]
            self.add("project_partners", id=self.next_id("project_partners"), project_id=pid, partner_id=partner,
                     reg_perm=1, active=1, created_at=when, updated_at=when, moderation_status="accepted")

    def same_instant_stages(self):
        """One project enters planning and execution at the same instant (a data error, as in production)."""
        by_project = {}
        for row in self.rows["projects_stage"]:
            by_project.setdefault(row["project_id"], []).append(row)
        projects = {p["project_id"]: p for p in self.rows["projects"]}
        for pid in sorted(by_project):
            p = projects[pid]
            rows = by_project[pid]
            if not (p["project_active"] and p["project_type"] == "project"):
                continue
            s2 = [r for r in rows if r["stage_id"] == 2]
            s3 = [r for r in rows if r["stage_id"] == 3]
            if len(s2) == 1 and len(s3) == 1 and s3[0]["stage_created_at"] > s2[0]["stage_created_at"]:
                s3[0]["stage_created_at"] = s2[0]["stage_created_at"]
                return

    # -------------------------------------------------------------- other tables
    def e_learning_progress(self):
        teachers = self.users_of("teacher")
        for t in teachers:
            for e in self.r.sample(self.rows["e_learnings"], self.r.randint(0, 3)):
                started = self.dt_between(dt.datetime(2021, 1, 1), dt.datetime(2026, 11, 1))
                self.add("teachers_e_learnings", id=self.next_id("teachers_e_learnings"), teacher_id=t["user_id"],
                         e_learning_id=e["id"], completed_at=started if self.chance(0.6) else None)

    def misc(self):
        schools = self.rows["schools"]
        students = self.users_of("student")
        projects = self.rows["projects"]
        for i, s in enumerate(self.r.sample(schools, 60), 1):
            self.add("ai_contest_school_ranking", school_id=s["school_id"], position=i, position_order=i,
                     points=1000 - i * 7)
        for i in range(1, 400):
            s = self.pick(schools)
            self.add("ai_contestants", id=f"c{i:05d}", full_name=f"Uczestnik {i}", email=f"contestant{i}@example.org",
                     type=self.pick(["student", "teacher", "universal"], [16, 2, 1]), rules_accept=1,
                     marketing_accept=1 if self.chance(0.5) else 0,
                     created_at=self.dt_between(dt.datetime(2025, 9, 1), dt.datetime(2026, 3, 1)),
                     school_id=s["school_id"], score=self.r.randint(0, 100) if self.chance(0.8) else None)
        for table in ("project_members_invitations", "project_members_join_request"):
            for _ in range(300):
                p, u = self.pick(projects), self.pick(students)
                resp = self.pick(["accepted", None, "rejected"], [84, 14, 2])
                when = self.dt_between(p["project_created_at"], p["project_created_at"] + dt.timedelta(days=60))
                self.add(table, id=self.next_id(table), user_id=u["user_id"], project_id=p["project_id"],
                         response=resp, responded_at=when + dt.timedelta(days=1) if resp else None, created_at=when)
        for _ in range(80):
            p, u = self.pick(projects), self.pick(students)
            self.add("project_members_resignations", id=self.next_id("project_members_resignations"),
                     user_id=u["user_id"], project_id=p["project_id"], reason="Brak czasu",
                     created_at=self.dt_between(dt.datetime(2025, 1, 1), dt.datetime(2026, 11, 1)))
        # legacy tables of earlier application versions (debt)
        for i in range(1, 160):
            ed = self.pick([e[0] for e in ref.EDITIONS[:2]] + ["2010/2011", "2011/2012", "2012/2013", "2013/2014", "2014/2015"])
            self.add("projects_history", project_id=i, project_original_id=50000 + i, project_name=f"Projekt archiwalny {i}",
                     project_edition=ed, project_format="Wydarzenie", project_topic=self.pick(ref.TOPICS)[0],
                     project_active=1 if self.chance(0.7) else 0, project_visible=1, project_wolf=0,
                     project_city=self.pick(self.rows["city"])["city_name"], project_www="")
            for _ in range(self.r.randint(1, 4)):
                self.add("projects_history_members", member_id=self.next_id("projects_history_members"),
                         project_id=i, member_active=1 if self.chance(0.8) else 0, user_id=self.pick(students)["user_id"])
        for i in range(1, 40):
            self.add("old_users", user_id=i, user_name=self.pick(ref.FIRST_NAMES), user_surname=self.pick(ref.LAST_NAMES),
                     user_email=f"old{i}@example.org")
        for i in range(1, 200):
            self.add("old_projects", project_id=i, project_original_id=50000 + i)
        for i in range(1, 60):
            self.add("old_schools", school_id=i, school_name=f"Szkoła archiwalna {i}")
        # questions and answers for quiz stages of the project courses
        qid = aid = 0
        for s in self.rows["course_stage"]:
            if s["course_id"] not in (1, 2, 3):
                continue
            for k in range(3):
                qid += 1
                self.add("questions", question_id=qid, stage_id=s["stage_id"], course_id=s["course_id"],
                         question_text=f"Pytanie quizowe {qid}", question_type="single-choice", question_active=1)
                for j in range(3):
                    aid += 1
                    self.add("questions_answers", answer_id=aid, question_id=qid, answer_text=f"Odpowiedź {j + 1}",
                             answer_order=j + 1, answer_valid=1 if j == 0 else 0)
        for q in self.r.sample(self.rows["quiz"], 600):
            self.add("quiz_answers", quiz_answer_id=self.next_id("quiz_answers"), quiz_id=q["quiz_id"],
                     question_id=self.r.randint(1, qid), answer_id=self.r.randint(1, aid))
        for u in self.r.sample(students, 250):
            self.add("users_certificates", user_certificate_id=self.next_id("users_certificates"), user_id=u["user_id"],
                     certificate_id=self.pick(ref.CERTIFICATES)[0],
                     certificate_granted_at=self.dt_between(dt.datetime(2018, 1, 1), dt.datetime(2026, 6, 1)),
                     certificate_active=1, certificate_edition=self.pick([e[0] for e in ref.EDITIONS]))
        for i in range(1, 30):
            self.add("articles", article_id=i, article_title=f"Artykuł {i}", article_text="-", article_visual="",
                     article_order=i, article_category="wiedza", stage_id=2, course_id=1, article_active=1)
        for _ in range(200):
            p, u = self.pick(projects), self.pick(students)
            self.add("project_course_article", article_id=self.r.randint(1, 29), user_id=u["user_id"],
                     project_id=p["project_id"], seen_at=self.dt_between(dt.datetime(2022, 1, 1), dt.datetime(2026, 11, 1)))
        for p in self.r.sample([p for p in projects if p["project_type"] == "ambassador"], 30):
            self.add("project_ambassador", project_id=p["project_id"], ambassador_total_reach=self.r.randint(0, 5000),
                     ambassador_promotion_supplies=1)
        for _ in range(500):
            u = self.pick(self.rows["users"])
            self.add("email", email_recipient_email=u["user_email"], email_recipient_name=u["user_name"],
                     email_created_at=self.dt_between(dt.datetime(2022, 1, 1), dt.datetime(2026, 11, 1)),
                     email_status=1, email_type="system", email_template="default", user_id=u["user_id"],
                     email_subject="Powiadomienie")

    def build(self):
        self.reference()
        self.schools()
        self.users()
        self.notifications()
        self.projects()
        self.fix_partners()
        self.same_instant_stages()
        self.e_learning_progress()
        self.misc()
        # deduplicate composite keys of project_course_article
        seen, rows = set(), []
        for r in self.rows.get("project_course_article", []):
            if (r["article_id"], r["user_id"]) not in seen:
                seen.add((r["article_id"], r["user_id"]))
                rows.append(r)
        self.rows["project_course_article"] = rows

    # ------------------------------------------------------------------ filling
    def default_value(self, col, i):
        t = col["type"]
        if col["enum"]:
            return col["enum"][0]
        if t in ("int", "tinyint", "smallint", "mediumint", "bigint", "float", "double", "decimal"):
            return 0
        if t == "json":
            return "[]"
        if t == "datetime" or t == "timestamp":
            return dt.datetime(2020, 1, 1)
        if t == "date":
            return dt.date(2020, 1, 1)
        if t == "time":
            return "00:00:00"
        if t in ("char", "varchar"):
            size = int(col["args"]) if col["args"] and col["args"].isdigit() else 16
            return f"x{i}"[:size]
        return ""

    def complete(self, table, rows):
        cols = self.schema[table]["cols"]
        names = [c["name"] for c in cols if not c["generated"]]
        given = {k for r in rows for k in r}
        out = []
        for i, row in enumerate(rows, 1):
            full = {}
            for c in cols:
                if c["generated"]:
                    continue
                if c["name"] in row:
                    full[c["name"]] = row[c["name"]]
                elif c["notnull"] and not c["auto"] and c["default"] is None:
                    full[c["name"]] = self.default_value(c, i)
                elif c["name"] in given:
                    full[c["name"]] = None if not c["notnull"] else self.default_value(c, i)
            out.append(full)
        unknown = {k for r in rows for k in r if not k.startswith("_")} - set(names)
        if unknown:
            raise ValueError(f"{table}: unknown columns {sorted(unknown)}")
        return out


def load_schema(cur):
    sql = (ROOT / "tools" / "ddl" / "full_schema.sql").read_text(encoding="utf-8")
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    cur.execute("SET NAMES utf8")
    for stmt in re.findall(r"CREATE TABLE `\w+` \(.*?\n\) ENGINE=[^;]*;", sql, re.S):
        cur.execute(stmt)
    cur.execute("SET NAMES utf8mb4")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8212)
    ap.add_argument("--user", default="root")
    ap.add_argument("--database", default="zwzt_synth")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    g = Gen(args.seed)
    g.build()
    conn = pymysql.connect(host=args.host, port=args.port, user=args.user,
                           password=os.environ.get("SYNTH_DB_PASSWORD", ""), charset="utf8mb4", autocommit=True)
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS `{args.database}`")
    cur.execute(f"CREATE DATABASE `{args.database}` DEFAULT CHARACTER SET latin1")
    cur.execute(f"USE `{args.database}`")
    load_schema(cur)
    cur.execute("SET SESSION sql_mode = %s", (SQL_MODE,))
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    total = 0
    for table, rows in g.rows.items():
        if table not in g.schema:
            raise ValueError(f"unknown table {table}")
        full = g.complete(table, rows)
        cols = list(full[0])
        for r in full:
            if list(r) != cols:
                raise ValueError(f"{table}: rows with different columns")
        stmt = f"INSERT INTO `{table}` ({', '.join('`%s`' % c for c in cols)}) VALUES ({', '.join(['%s'] * len(cols))})"
        for k in range(0, len(full), 2000):
            cur.executemany(stmt, [tuple(r[c] for c in cols) for r in full[k:k + 2000]])
        total += len(full)
        print(f"{table:40s} {len(full):7d}")
    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    print(f"total rows: {total}")


if __name__ == "__main__":
    main()
