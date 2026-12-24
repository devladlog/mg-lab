#!/usr/bin/env python3
"""teamsctx: check the Teams context use of a canvas app kept as Power Apps YAML (PPL-39).

Rules (Microsoft Learn, "Embed a canvas app as personal app in Teams > Use context from Teams", read 23 Dec 2026):
  R1  every Param("...") key is one Learn lists for Teams: locale, channelId, channelType, chatId, groupId,
      hostClientType, subEntityId, teamId, teamType, theme, userTeamRole (case as written by Learn)
  R2  groupId is flagged: Learn says it isn't supported with private channels
  R3  the Teams integration object (Teams.ThisChannel, Teams.ThisTeam, Teams.Theme, TeamsTheme.) is flagged: it is the
      object of apps built inside Teams on Dataverse for Teams, not of a regular canvas app added to Teams
  R4  an app that reads Param("theme") must have a fallback (Coalesce or IsBlank) so it still works outside Teams
Usage: python3 teamsctx.py check <folder with *.pa.yaml>   (exit 1 on any finding)
       python3 teamsctx.py keys  <folder>                    (list the Param keys used, with the file)
"""
import pathlib
import re
import sys

LEARN_KEYS = ["locale", "channelId", "channelType", "chatId", "groupId", "hostClientType", "subEntityId",
              "teamId", "teamType", "theme", "userTeamRole"]
PARAM = re.compile(r'Param\(\s*"([^"]+)"\s*\)')
TEAMS_OBJECT = re.compile(r'\bTeams\.(ThisChannel|ThisTeam|Theme)\b|\bTeamsTheme\.')


def files(folder):
    return sorted(pathlib.Path(folder).glob("*.pa.yaml"))


def param_keys(text):
    return PARAM.findall(text)


def findings(folder):
    out = []
    reads_theme = False
    has_fallback = False
    for f in files(folder):
        text = f.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue   # YAML comments may name what the app must not use
            for key in param_keys(line):
                if key not in LEARN_KEYS:
                    out.append(f"{f.name}:{n} R1 Param(\"{key}\") is not a Teams context key on Learn's list")
                if key == "groupId":
                    out.append(f"{f.name}:{n} R2 Param(\"groupId\") is not supported with private channels")
                if key == "theme":
                    reads_theme = True
                    if "Coalesce(" in line or "IsBlank(" in line:
                        has_fallback = True
            if TEAMS_OBJECT.search(line):
                out.append(f"{f.name}:{n} R3 Teams integration object: only in apps built inside Teams")
    if reads_theme and not has_fallback:
        out.append("R4 Param(\"theme\") is read without Coalesce/IsBlank: outside Teams it is blank")
    return out


def main(argv):
    if len(argv) != 3 or argv[1] not in ("check", "keys"):
        print(__doc__.strip().splitlines()[-2].strip())
        return 2
    folder = argv[2]
    if argv[1] == "keys":
        for f in files(folder):
            for key in sorted(set(param_keys(f.read_text(encoding="utf-8")))):
                print(f"{f.name:22} {key}")
        return 0
    found = findings(folder)
    for line in found:
        print("FAIL", line)
    print(f"{len(files(folder))} files, {len(found)} findings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
