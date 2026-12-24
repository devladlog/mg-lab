#!/usr/bin/env python3
"""mb230_lab.py: the MB-230 series lab kit for your Customer Service trial (Contoso Bikes Service Desk, fictional data).

Commands
  plan                 print what `seed` would create, without any network call (rehearsal, no sign-in)
  seed [--apply]       create the missing lab rows (subjects, products, accounts, contacts, knowledge articles and
                       translations, 10 open cases with notes, 60 resolved historical cases); dry run unless --apply
  check                count the seeded rows and say what is missing
  kb-check             knowledge hygiene for Copilot: state, latest version, language and content length per article
  sla --case TITLE     the SLA KPI instances of one case (name, status, warning and failure time)
  teardown [--apply]   delete the seeded rows only (importsequencenumber = marker); dry run unless --apply
  export-historical    write data/historical-cases.json from historical.py (no network)

Connection: DATAVERSE_URL is your environment URL (set it in the shell; it's never printed). The token is
DATAVERSE_ACCESS_TOKEN if you set it, otherwise it comes from your own Azure CLI session:
`az account get-access-token --resource <environment URL>`. The kit never signs in: run `az login` first. If the
session has expired, it stops and says so. Tokens, e-mail addresses and record ids are never printed. Python 3.9 or
later, standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
API_PATH = "api/data/v9.2"
FORMATTED = 'odata.include-annotations="OData.Community.Display.V1.FormattedValue"'
LCID = {"en-US": 1033, "pt-PT": 2070}


class LabError(Exception):
    pass


def load_seed() -> dict:
    return json.loads((DATA / "seed.json").read_text(encoding="utf-8"))


def load_historical() -> list:
    return json.loads((DATA / "historical-cases.json").read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------------------------- connection
def az_token(env_url: str) -> str:
    """Access token for the environment: DATAVERSE_ACCESS_TOKEN, or your Azure CLI session. Never printed or stored."""
    if os.environ.get("DATAVERSE_ACCESS_TOKEN", "").strip():
        return os.environ["DATAVERSE_ACCESS_TOKEN"].strip()
    exe = shutil.which("az") or shutil.which("az.cmd")
    if not exe:
        raise LabError("Azure CLI (az) not found on PATH")
    env = dict(os.environ)
    cmd = [exe, "account", "get-access-token", "--resource", env_url.rstrip("/"), "--query", "accessToken", "-o", "tsv"]
    out = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=90)
    if out.returncode != 0 or not out.stdout.strip():
        raise LabError("no token from the Azure CLI: run `az login` first (this kit never signs in), or set "
                       "DATAVERSE_ACCESS_TOKEN.")
    return out.stdout.strip()


def odata_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


class WebApi:
    """Minimal Dataverse Web API client: retries 429/503 with Retry-After, returns JSON, never logs headers."""

    def __init__(self, env_url: str, token: Callable[[], str], sleep: Callable[[float], None] = time.sleep):
        self.base = env_url.rstrip("/") + "/" + API_PATH + "/"
        self._token, self._sleep = token, sleep
        self._cached: Optional[str] = None

    def _call(self, method: str, path: str, body: Any = None, prefer: Optional[str] = None) -> Any:
        url = path if path.startswith("http") else self.base + path.lstrip("/")
        data = json.dumps(body).encode("utf-8") if body is not None else None
        for attempt in range(6):
            if self._cached is None:
                self._cached = self._token()
            req = urllib.request.Request(url, data=data, method=method)
            req.add_header("Authorization", "Bearer " + self._cached)
            req.add_header("Accept", "application/json")
            req.add_header("OData-MaxVersion", "4.0")
            req.add_header("OData-Version", "4.0")
            if data is not None:
                req.add_header("Content-Type", "application/json; charset=utf-8")
            if method == "PATCH":
                req.add_header("If-Match", "*")
            if prefer:
                req.add_header("Prefer", prefer)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    raw = r.read()
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and attempt < 5:
                    self._sleep(float(e.headers.get("Retry-After") or 2 ** attempt))
                    continue
                if e.code == 401 and attempt == 0:
                    self._cached = None
                    continue
                try:
                    msg = json.loads(e.read()).get("error", {}).get("message", "")
                except Exception:
                    msg = ""
                raise LabError(f"HTTP {e.code} on {method} {path.split('?')[0]}: {msg[:200]}") from None
        raise LabError("too many retries")

    # high-level operations used by the commands (the tests replace this class with an in-memory fake)
    def whoami(self) -> dict:
        me = self._call("GET", "WhoAmI")
        user = self._call("GET", f"systemusers({me['UserId']})?$select=internalemailaddress,fullname")
        return {"id": me["UserId"], "email": user.get("internalemailaddress") or "", "name": user.get("fullname", "")}

    def find(self, entityset: str, select: List[str], formatted: bool = False, **eq: Any) -> List[dict]:
        flt = " and ".join(f"{k} eq {odata_str(v) if isinstance(v, str) else json.dumps(v)}" for k, v in eq.items())
        q = f"{entityset}?$select={','.join(select)}" + (f"&$filter={urllib.parse.quote(flt)}" if flt else "")
        rows, url = [], q
        while url:
            page = self._call("GET", url, prefer=("odata.maxpagesize=500" + ("," + FORMATTED if formatted else "")))
            rows.extend(page.get("value", []))
            url = page.get("@odata.nextLink")
        return rows

    def create(self, entityset: str, body: dict, key: str) -> str:
        row = self._call("POST", f"{entityset}?$select={key}", body, prefer="return=representation")
        return row[key]

    def update(self, entityset: str, rid: str, body: dict) -> None:
        self._call("PATCH", f"{entityset}({rid})", body)

    def delete(self, entityset: str, rid: str) -> None:
        self._call("DELETE", f"{entityset}({rid})")

    def action(self, name: str, body: dict) -> dict:
        return self._call("POST", name, body)

    def bound(self, entityset: str, rid: str, name: str, body: dict) -> dict:
        return self._call("POST", f"{entityset}({rid})/Microsoft.Dynamics.CRM.{name}", body)


class Planner:
    """Dry run: reads go to the inner API (or return nothing when offline); writes are recorded, never sent."""

    def __init__(self, inner: Optional[Any] = None):
        self.inner, self.writes, self._n = inner, [], 0

    def whoami(self) -> dict:
        return self.inner.whoami() if self.inner else {"id": "planned-user", "email": "<your account>", "name": "your account"}

    def find(self, entityset, select, formatted=False, **eq):
        return self.inner.find(entityset, select, formatted, **eq) if self.inner else []

    def create(self, entityset, body, key):
        self._n += 1
        self.writes.append(("create", entityset, _label(body)))
        return f"planned-{self._n}"

    def update(self, entityset, rid, body):
        self.writes.append(("update", entityset, ",".join(sorted(body))))

    def delete(self, entityset, rid):
        self.writes.append(("delete", entityset, ""))

    def action(self, name, body):
        self.writes.append(("action", name, ""))
        return {"knowledgearticleid": f"planned-{name}"}

    def bound(self, entityset, rid, name, body):
        self.writes.append(("action", f"{entityset}/{name}", ""))
        return {}


def _label(body: dict) -> str:
    for k in ("title", "name", "fullname", "subject"):
        if body.get(k):
            return str(body[k])
    if body.get("firstname"):
        return f"{body['firstname']} {body.get('lastname', '')}".strip()
    return ""


# ----------------------------------------------------------------------------------------------- seed
class Seeder:
    def __init__(self, api: Any, seed: dict, historical: list, out: Callable[[str], None] = print):
        self.api, self.seed, self.hist, self.out = api, seed, historical, out
        self.marker = seed["marker"]
        self.ids: Dict[str, Dict[str, str]] = {"subject": {}, "product": {}, "account": {}, "contact": {}, "lang": {},
                                               "article": {}}
        self.created = 0

    def _one(self, entityset: str, key: str, select: List[str], **eq) -> Optional[dict]:
        rows = self.api.find(entityset, [key] + select, **eq)
        return rows[0] if rows else None

    def _create(self, entityset: str, body: dict, key: str, what: str) -> str:
        body = dict(body)
        body.setdefault("importsequencenumber", self.marker)
        rid = self.api.create(entityset, body, key)
        self.created += 1
        self.out(f"  + {what}")
        return rid

    def run(self) -> int:
        me = self.api.whoami()
        self.out("Subjects")
        for title in self.seed["subjects"]:
            row = self._one("subjects", "subjectid", ["title"], title=title)
            self.ids["subject"][title] = row["subjectid"] if row else self._create(
                "subjects", {"title": title}, "subjectid", f"subject {title}")
        self.out("Languages")
        for code, lcid in LCID.items():
            row = self._one("languagelocales", "languagelocaleid", ["code"], localeid=lcid)
            if not row and not isinstance(self.api, Planner):
                raise LabError(f"language {code} not found in languagelocales")
            self.ids["lang"][code] = row["languagelocaleid"] if row else f"planned-lang-{code}"
        self._products()
        self.out("Accounts")
        for a in self.seed["accounts"]:
            row = self._one("accounts", "accountid", ["name"], name=a["name"])
            self.ids["account"][a["name"]] = row["accountid"] if row else self._create(
                "accounts", a, "accountid", f"account {a['name']}")
        self.out("Contacts")
        for c in self.seed["contacts"]:
            full = f"{c['firstname']} {c['lastname']}"
            row = self._one("contacts", "contactid", ["fullname"], fullname=full)
            if row:
                self.ids["contact"][full] = row["contactid"]
                continue
            body = {k: v for k, v in c.items() if k not in ("account", "test_sender")}
            body["parentcustomerid_account@odata.bind"] = f"/accounts({self.ids['account'][c['account']]})"
            if c.get("test_sender"):
                if not me.get("email"):
                    raise LabError("your user has no primary e-mail address; the test sender can't be created")
                body["emailaddress1"] = me["email"]
            self.ids["contact"][full] = self._create("contacts", body, "contactid", f"contact {full}" + (
                " (e-mail set to your own address, not shown)" if c.get("test_sender") else ""))
        self._articles()
        self._cases()
        self.out(f"Done: {self.created} row(s) {'planned' if isinstance(self.api, Planner) else 'created'}.")
        return self.created

    def _products(self) -> None:
        self.out("Products")
        sched = self._one("uomschedules", "uomscheduleid", ["name"], name="Default Unit")
        if not sched and not isinstance(self.api, Planner):
            self.out("  ! unit group 'Default Unit' not found: products skipped (cases are created without a product)")
            return
        sid = sched["uomscheduleid"] if sched else "planned-uomschedule"
        base = self._one("uoms", "uomid", ["name"], _uomscheduleid_value=sid, isschedulebaseuom=True) if sched else None
        uid = base["uomid"] if base else "planned-uom"
        for p in self.seed["products"]:
            row = self._one("products", "productid", ["name", "statecode"], productnumber=p["productnumber"])
            if row:
                self.ids["product"][p["name"]] = row["productid"]
                if row.get("statecode") == 2:   # Draft: publish so cases can use it
                    self.api.bound("products", row["productid"], "PublishProductHierarchy", {})
                continue
            body = dict(p)
            body.update({"defaultuomscheduleid@odata.bind": f"/uomschedules({sid})",
                         "defaultuomid@odata.bind": f"/uoms({uid})", "quantitydecimal": 0})
            pid = self._create("products", body, "productid", f"product {p['name']}")
            self.api.bound("products", pid, "PublishProductHierarchy", {})
            self.ids["product"][p["name"]] = pid

    def _article_body(self, a: dict, lang: str) -> dict:
        return {"title": a["title"], "keywords": a["keywords"], "description": a["description"][:155],
                "content": a["content"], "subjectid@odata.bind": f"/subjects({self.ids['subject'][a['subject']]})",
                "languagelocaleid@odata.bind": f"/languagelocales({self.ids['lang'][lang]})"}

    def _publish(self, rid: str) -> None:
        self.api.update("knowledgearticles", rid, {"statecode": 3, "statuscode": 7})

    def _articles(self) -> None:
        self.out("Knowledge articles (English, published)")
        for a in self.seed["articles"]:
            row = self._one("knowledgearticles", "knowledgearticleid", ["title", "statecode"], title=a["title"],
                            islatestversion=True)
            if row:
                self.ids["article"][a["key"]] = row["knowledgearticleid"]
                continue
            rid = self._create("knowledgearticles", self._article_body(a, "en-US"), "knowledgearticleid",
                               f"article {a['title']}")
            self._publish(rid)
            self.ids["article"][a["key"]] = rid
        self.out("Translations (Portuguese, Portugal, published)")
        for t in self.seed["translations"]:
            if self._one("knowledgearticles", "knowledgearticleid", ["title"], title=t["title"], islatestversion=True):
                continue
            src = self.ids["article"][t["of"]]
            res = self.api.action("CreateKnowledgeArticleTranslation", {
                "Source": {"@odata.type": "Microsoft.Dynamics.CRM.knowledgearticle", "knowledgearticleid": src},
                "Language": {"@odata.type": "Microsoft.Dynamics.CRM.languagelocale",
                             "languagelocaleid": self.ids["lang"]["pt-PT"]},
                "IsMajor": True})
            rid = res.get("knowledgearticleid")
            self.api.update("knowledgearticles", rid, {k: t[k] for k in ("title", "keywords", "content")} |
                            {"description": t["description"][:155]})
            self._publish(rid)
            self.created += 1
            self.out(f"  + translation {t['title']}")
        self.out("Draft articles")
        for a in self.seed["draft_articles"]:
            if not self._one("knowledgearticles", "knowledgearticleid", ["title"], title=a["title"]):
                self._create("knowledgearticles", self._article_body(a, "en-US"), "knowledgearticleid",
                             f"draft article {a['title']}")

    def _case_body(self, c: dict) -> dict:
        body = {"title": c["title"], "description": c["description"], "prioritycode": c["priority"],
                "caseorigincode": c["origin"], "casetypecode": c["type"],
                "customerid_account@odata.bind": f"/accounts({self.ids['account'][c['account']]})",
                "subjectid@odata.bind": f"/subjects({self.ids['subject'][c['subject']]})"}
        if c.get("contact") in self.ids["contact"]:
            body["primarycontactid@odata.bind"] = f"/contacts({self.ids['contact'][c['contact']]})"
        if c.get("product") in self.ids["product"]:
            body["productid@odata.bind"] = f"/products({self.ids['product'][c['product']]})"
        return body

    def _cases(self) -> None:
        self.out("Open cases")
        for c in self.seed["open_cases"]:
            if self._one("incidents", "incidentid", ["title"], title=c["title"], statecode=0):
                continue
            rid = self._create("incidents", self._case_body(c), "incidentid", f"case {c['title']}")
            for note in c.get("notes", []):
                self.api.create("annotations", {"subject": "Call notes", "notetext": note,
                                                "objectid_incident@odata.bind": f"/incidents({rid})"}, "annotationid")
        self.out("Resolved historical cases")
        resolved = 0
        for c in self.hist:
            rows = self.api.find("incidents", ["incidentid", "statecode"], title=c["title"])
            if any(r.get("statecode") == 1 for r in rows):
                continue
            rid = rows[0]["incidentid"] if rows else self._create("incidents", self._case_body(c), "incidentid",
                                                                   f"historical case {c['title']}")
            self.api.action("CloseIncident", {
                "IncidentResolution": {"@odata.type": "Microsoft.Dynamics.CRM.incidentresolution",
                                       "subject": c["resolution"][:200], "timespent": 30,
                                       "incidentid@odata.bind": f"/incidents({rid})"},
                "Status": c["resolution_status"]})
            resolved += 1
        self.out(f"  {resolved} historical case(s) resolved")


# ----------------------------------------------------------------------------------------------- check, kb-check, sla
def check(api: Any, seed: dict, historical: list, out=print) -> int:
    missing = 0

    def line(label, have, want):
        nonlocal missing
        ok = have >= want
        missing += 0 if ok else 1
        out(f"{'OK ' if ok else 'MISS'} {label:<38} {have}/{want}")

    line("subjects", sum(bool(api.find("subjects", ["subjectid"], title=t)) for t in seed["subjects"]),
         len(seed["subjects"]))
    line("products", sum(bool(api.find("products", ["productid"], productnumber=p["productnumber"], statecode=0))
                         for p in seed["products"]), len(seed["products"]))
    line("accounts", sum(bool(api.find("accounts", ["accountid"], name=a["name"])) for a in seed["accounts"]),
         len(seed["accounts"]))
    contacts = [c for c in seed["contacts"]]
    line("contacts", sum(bool(api.find("contacts", ["contactid"], fullname=f"{c['firstname']} {c['lastname']}"))
                         for c in contacts), len(contacts))
    me = api.whoami()
    sender = next(c for c in contacts if c.get("test_sender"))
    rows = api.find("contacts", ["contactid", "emailaddress1"], fullname=f"{sender['firstname']} {sender['lastname']}")
    same = bool(rows) and (rows[0].get("emailaddress1") or "").lower() == (me.get("email") or "").lower() != ""
    out(f"{'OK ' if same else 'MISS'} {'test sender uses your address':<38} {'yes' if same else 'no'}")
    missing += 0 if same else 1
    line("articles, English, published", sum(bool(api.find("knowledgearticles", ["knowledgearticleid"], title=a["title"],
                                                           statecode=3, islatestversion=True)) for a in seed["articles"]),
         len(seed["articles"]))
    line("translations, Portuguese, published", sum(bool(api.find("knowledgearticles", ["knowledgearticleid"],
                                                                  title=t["title"], statecode=3, islatestversion=True))
                                                    for t in seed["translations"]), len(seed["translations"]))
    line("draft articles", sum(bool(api.find("knowledgearticles", ["knowledgearticleid"], title=a["title"], statecode=0))
                               for a in seed["draft_articles"]), len(seed["draft_articles"]))
    line("open cases", sum(bool(api.find("incidents", ["incidentid"], title=c["title"], statecode=0))
                           for c in seed["open_cases"]), len(seed["open_cases"]))
    line("resolved historical cases", sum(bool(api.find("incidents", ["incidentid"], title=c["title"], statecode=1))
                                          for c in historical), len(historical))
    out("Lab ready." if not missing else f"{missing} item(s) missing: run `seed --apply`.")
    return 1 if missing else 0


def _words(html: str) -> int:
    import re
    return len(re.sub(r"<[^>]+>", " ", html or "").split())


# Learn, "Supported languages for Copilot features", row "Copilot - Ask a question" (checked 23 Dec 2026): every
# language in the table except Portuguese (Portugal). Re-check the table before you rely on it.
COPILOT_ASK_LANGS = {"en", "ar", "da", "nl", "fr", "de", "it", "ja", "zh-cn", "es", "pt-br", "th", "cs", "fi", "el", "he",
                     "ko", "nb", "pl", "ru", "sv", "tr", "vi"}


def copilot_language(code: str) -> bool:
    """True when Copilot's Ask a question supports this language code (for example en-US, pt-BR; not pt-PT)."""
    c = (code or "").lower()
    base = c.split("-")[0]
    if c in COPILOT_ASK_LANGS:
        return True
    return base not in ("pt", "zh") and base in COPILOT_ASK_LANGS


def kb_check(api: Any, out=print) -> int:
    """Copilot uses only Published, latest-version articles, only their Content, and only articles in the user
    interface language, which must itself be a language Copilot supports."""
    langs = {r["languagelocaleid"]: r.get("code", "?") for r in api.find("languagelocales", ["languagelocaleid", "code"],
                                                                          statecode=0)}
    rows = api.find("knowledgearticles", ["title", "statecode", "islatestversion", "content", "_languagelocaleid_value"],
                    formatted=True)
    rows = [r for r in rows if r.get("islatestversion")]
    rows.sort(key=lambda r: (langs.get(r.get("_languagelocaleid_value"), "?"), r.get("title", "")))
    out(f"{'Title':<52} {'State':<10} {'Lang':<6} {'Words':>5}  Copilot")
    ready = 0
    for r in rows:
        state = r.get("statecode@OData.Community.Display.V1.FormattedValue") or str(r.get("statecode"))
        words = _words(r.get("content", ""))
        lang = langs.get(r.get("_languagelocaleid_value"), "?")
        usable = r.get("statecode") == 3 and words >= 30
        ok = usable and copilot_language(lang)
        ready += ok
        verdict = "ready" if ok else ("language" if usable else "not used")
        out(f"{r.get('title', '')[:52]:<52} {state:<10} {lang:<6} {words:>5}  {verdict}")
    out(f"{ready} of {len(rows)} latest-version article(s) can ground Copilot answers (Published, with content, in a "
        f"language Copilot supports). 'language' = knowledge search only: Copilot doesn't support that UI language.")
    return 0


def sla(api: Any, title: str, out=print) -> int:
    cases = api.find("incidents", ["incidentid", "title", "ticketnumber"], title=title)
    if not cases:
        out(f"No case titled '{title}'.")
        return 1
    c = cases[-1]
    rows = api.find("slakpiinstances", ["name", "status", "warningtime", "failuretime", "succeededon", "createdon"],
                    formatted=True, _regarding_value=c["incidentid"])
    rows.sort(key=lambda r: r.get("createdon", ""))
    out(f"{c.get('ticketnumber', '')} {c['title']}: {len(rows)} SLA KPI instance(s)")
    out(f"{'KPI instance':<34} {'Status':<24} {'Warning':<17} {'Failure':<17}")
    for r in rows:
        f = lambda k: (r.get(f"{k}@OData.Community.Display.V1.FormattedValue") or str(r.get(k) or ""))[:17]
        out(f"{(r.get('name') or '')[:34]:<34} {f('status'):<24} {f('warningtime'):<17} {f('failuretime'):<17}")
    return 0


def teardown(api: Any, seed: dict, historical: list, out=print) -> int:
    marker, n = seed["marker"], 0
    titles = [t["title"] for t in seed["translations"]]
    for es, key in (("incidents", "incidentid"), ("knowledgearticles", "knowledgearticleid"), ("contacts", "contactid"),
                    ("accounts", "accountid"), ("products", "productid"), ("subjects", "subjectid")):
        rows = api.find(es, [key], importsequencenumber=marker)
        if es == "knowledgearticles":
            for t in titles:
                rows += api.find(es, [key], title=t)
        for r in rows:
            try:
                api.delete(es, r[key])
                n += 1
            except LabError as e:
                out(f"  ! {es}: {e}")
        out(f"{es}: {len(rows)} seeded row(s)")
    out(f"{n} row(s) {'planned for deletion' if isinstance(api, Planner) else 'deleted'}; unseeded data untouched.")
    return 0


# ----------------------------------------------------------------------------------------------- CLI
def connect() -> WebApi:
    url = os.environ.get("DATAVERSE_URL", "").strip()
    if not url.startswith("https://"):
        raise LabError("set DATAVERSE_URL to your environment URL, for example https://<your environment>.crm.dynamics.com "
                       "(it's never printed)")
    return WebApi(url, lambda: az_token(url))


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="mb230_lab.py", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    s = sub.add_parser("seed")
    s.add_argument("--apply", action="store_true")
    sub.add_parser("check")
    sub.add_parser("kb-check")
    s = sub.add_parser("sla")
    s.add_argument("--case", required=True)
    s = sub.add_parser("teardown")
    s.add_argument("--apply", action="store_true")
    sub.add_parser("export-historical")
    a = p.parse_args(argv)
    try:
        if a.cmd == "export-historical":
            sys.path.insert(0, str(HERE))
            from historical import historical_cases
            (DATA / "historical-cases.json").write_text(json.dumps(historical_cases(), indent=1, ensure_ascii=False)
                                                        + "\n", encoding="utf-8")
            print("data/historical-cases.json written")
            return 0
        seed, hist = load_seed(), load_historical()
        if a.cmd == "plan":
            pl = Planner()
            Seeder(pl, seed, hist).run()
            print(f"{len(pl.writes)} write(s) planned; nothing sent.")
            return 0
        api = connect()
        if a.cmd == "seed":
            target = api if a.apply else Planner(api)
            Seeder(target, seed, hist).run()
            if not a.apply:
                print("Dry run: nothing written. Add --apply to create the rows.")
            return 0
        if a.cmd == "check":
            return check(api, seed, hist)
        if a.cmd == "kb-check":
            return kb_check(api)
        if a.cmd == "sla":
            return sla(api, a.case)
        if a.cmd == "teardown":
            return teardown(api if a.apply else Planner(api), seed, hist)
    except LabError as e:
        print(f"mb230_lab: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
