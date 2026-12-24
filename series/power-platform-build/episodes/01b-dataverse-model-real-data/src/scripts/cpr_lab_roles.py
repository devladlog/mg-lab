"""Create, assign or remove the temporary Season 1 persona roles in src/security/lab-roles.json (before the demo).

  python cpr_lab_roles.py apply  --env-url URL --user alex=$env:MG_ALEX_UPN --user sam=$env:MG_SAM_UPN ...   (plan)
  python cpr_lab_roles.py apply  --env-url URL --user ... --yes        (creates the roles and assigns them)
  python cpr_lab_roles.py remove --env-url URL --yes                   (deletes the roles; part 10A replaces them)

Each role is created in the root business unit, gets every privilege of Basic User (RetrieveRolePrivilegesRole) plus
the table privileges in the JSON (AddPrivilegesRole), and is assigned to the mapped users. Existing roles are reused and
existing assignments skipped, so a second run changes nothing. The roles are not added to the solution.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv import DataverseClient, DataverseError  # noqa: E402

ROLES = Path(__file__).resolve().parents[1] / "security" / "lab-roles.json"


def privilege_names(role):
    """prv<Right><table schema name>, e.g. prvReadcpr_PurchaseRequest, with the depth the JSON asks for."""
    return [(f"prv{right}{p['table']}", p["depth"]) for p in role["privileges"] for right in p["rights"]]


def esc(value):
    return value.replace("'", "''")


class LabRoles:
    def __init__(self, client, spec, users):
        self.c, self.spec, self.users = client, spec, users

    def root_bu(self):
        return self.c.get("businessunits?$select=businessunitid&$filter=_parentbusinessunitid_value eq null")["value"][0]["businessunitid"]

    def role_id(self, name, bu):
        rows = self.c.get(f"roles?$select=roleid&$filter=name eq '{esc(name)}' and _businessunitid_value eq {bu}")["value"]
        return rows[0]["roleid"] if rows else None

    def privileges(self, role, bu):
        base = self.role_id(self.spec["copyFrom"], bu)
        found = self.c.get(f"RetrieveRolePrivilegesRole(RoleId={base})")["RolePrivileges"] if base else []
        wanted = {p["PrivilegeName"]: p for p in found}
        for name, depth in privilege_names(role):
            rows = self.c.get(f"privileges?$select=privilegeid,name&$filter=name eq '{name}'")["value"]
            if not rows:
                raise DataverseError(404, f"privilege {name} not found (is the table created?)")
            wanted[name] = {"PrivilegeId": rows[0]["privilegeid"], "PrivilegeName": name, "Depth": depth, "BusinessUnitId": bu}
        return [{"PrivilegeId": p["PrivilegeId"], "Depth": p["Depth"], "BusinessUnitId": bu, "PrivilegeName": n}
                for n, p in sorted(wanted.items())]

    def apply(self, out=print):
        bu = self.root_bu()
        for role in self.spec["roles"]:
            rid = self.role_id(role["name"], bu)
            if not rid:
                self.c.write("POST", "roles", {"name": role["name"], "businessunitid@odata.bind": f"/businessunits({bu})"},
                             label="Role", name=role["name"])
                rid = "<new role id>" if self.c.plan else self.role_id(role["name"], bu)
            privs = self.privileges(role, bu)
            self.c.write("POST", f"roles({rid})/Microsoft.Dynamics.CRM.AddPrivilegesRole", {"Privileges": privs},
                         label="Privileges", name=f"{role['name']}: {len(privs)} privileges")
            for alias in role["users"]:
                upn = self.users.get(alias)
                if not upn:
                    out(f"Skip          {alias}: no --user {alias}=<UPN> given")
                    continue
                rows = self.c.get(f"systemusers?$select=systemuserid&$filter=domainname eq '{esc(upn)}'")["value"]
                if not rows:
                    raise DataverseError(404, f"no user for alias {alias}")
                uid = rows[0]["systemuserid"]
                assigned = {r["name"] for r in self.c.get(f"systemusers({uid})/systemuserroles_association?$select=name")["value"]}
                if role["name"] not in assigned:
                    self.c.write("POST", f"systemusers({uid})/systemuserroles_association/$ref",
                                 {"@odata.id": f"{self.c.base}roles({rid})"}, label="Assign", name=f"{role['name']} to {alias}")
        out(f"{len(self.c.writes)} requests {'planned' if self.c.plan else 'sent'}")

    def remove(self, out=print):
        bu = self.root_bu()
        for role in self.spec["roles"]:
            rid = self.role_id(role["name"], bu)
            if rid:
                self.c.write("DELETE", f"roles({rid})", label="Role", name=role["name"])
        out(f"{len(self.c.writes)} deletes {'planned' if self.c.plan else 'sent'}")


def main(argv=None, transport=None, out=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["apply", "remove"])
    ap.add_argument("--env-url", required=True)
    ap.add_argument("--user", action="append", default=[], help="alias=UPN (aliases: alex, sam, jordan, riley)")
    ap.add_argument("--yes", action="store_true", help="send the requests (default: print the plan)")
    ap.add_argument("--roles", default=str(ROLES))
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.roles).read_text(encoding="utf-8"))
    users = dict(u.split("=", 1) for u in a.user)
    client = DataverseClient(a.env_url, transport=transport, plan=not a.yes, out=out)
    try:
        lab = LabRoles(client, spec, users)
        lab.apply(out) if a.command == "apply" else lab.remove(out)
        return 0
    except DataverseError as err:
        out(f"ERROR {err}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
