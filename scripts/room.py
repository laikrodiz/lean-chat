"""One private append-only council on a shared POSIX filesystem (Python 3)."""
import fcntl
from collections import Counter
import html
import json
import os
from pathlib import Path
import sys
import tempfile
import time


def require(ok, why):
    if not ok:
        raise ValueError(why)


def seat_labels(models):
    greek = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu".split()
    require(2 <= len(models) <= len(greek), "expected 2 to 12 seats")
    totals, seen = Counter(models), Counter()
    labels = []
    for model in models:
        require(0 < len(model) <= 120 and model == model.strip() and model.isprintable(),
                "invalid model label")
        suffix = " " + greek[seen[model]] if totals[model] > 1 else ""
        labels.append(model + suffix)
        seen[model] += 1
    require(len(set(labels)) == len(labels), "ambiguous seat labels")
    return labels


def state(header, rows):
    version, votes = 0, set()
    for r in rows:
        kind, name = r["kind"], r["name"]
        if kind == "propose":
            version, votes = r["version"], set()
        elif kind == "agree":
            votes.add(name)
        elif kind == "object":
            votes.discard(name)
    if votes == set(header["members"]):
        status = "UNANIMOUS"
    elif (rows and rows[-1]["kind"] == "stop") or time.time() >= header["deadline"]:
        status = "UNRESOLVED"
    else:
        status = "OPEN"
    return version, votes, status


def render(header, rows):
    e = html.escape
    _, _, status = state(header, rows)
    props = [r for r in rows if r["kind"] == "propose"]
    decision = (props[-1]["body"] if status == "UNANIMOUS" else
                "No unanimous decision." if status == "UNRESOLVED" else "Discussion in progress.")
    parts = ['<section class="lean-chat"><style>.lean-chat{max-width:64ch;line-height:1.5}'
             '.lean-chat h3{font-size:.92em;margin:0 0 .4em}.lean-chat p{margin:0 0 1em}'
             '.lean-chat details{border-top:1px solid var(--border)}'
             '.lean-chat summary{cursor:pointer;padding:.65em 0}</style><h3>Question</h3><p>',
             e(header["question"]), '</p><h3>Council decision</h3><p style="white-space:pre-line">',
             e(decision), "</p>"]
    parts.append(f"<details><summary>Conversation · {len(rows)} messages</summary>")
    for i,r in enumerate(rows,1):
        kind, name, v = r["kind"], e(r["name"]), r["version"]
        if kind == "agree":
            parts.append(f"<p><small>#{i}</small>　✓ {name} approved v{v}</p>")
        else:
            label = {"say":"","propose":f" · Proposal v{v}","object":f" · Objection to v{v}","stop":" · Stopped"}[kind]
            index = header["members"].index(r["name"])+1 if r["name"] in header["members"] else 1
            parts.append(f'<article style="border-left:3px solid var(--chart-{1+(index-1)%6});padding-left:12px"><small>#{i}{label}</small>　<b>{name}</b><p>{e(r["body"])}</p></article>')
    return "".join(parts)+"</details></section>"


def main(args):
    cmd, *args = args
    if cmd == "new":
        question, *models = args
        require(0 < len(question.strip()) <= 4000, "invalid question")
        members = seat_labels(models)
        path = Path(tempfile.mkdtemp(prefix="lean-chat-")) / "room.jsonl"
        with path.open("x") as f:
            print(json.dumps(dict(question=question,members=members,deadline=time.time()+240)),file=f)
        print(path)
        return
    path, *args = args
    reading = cmd in ("read","wait","html")
    limit = time.monotonic()+15
    while True:
        with open(path, "r" if reading else "r+") as f:
            fcntl.flock(f,fcntl.LOCK_SH if reading else fcntl.LOCK_EX)
            h, *rs = map(json.loads,f)
            v, votes, status = state(h,rs)
            if not reading:
                require(status=="OPEN","closed: "+status)
                require(cmd in ("stop","say","propose","agree","object"),"unknown command")
                if cmd=="stop":
                    who, body = "Lead", args[0]
                else:
                    who = args[0]
                    require(who in h["members"],"unknown participant")
                    if cmd!="say":
                        require(set(r["name"] for r in rs)>=set(h["members"]),"wait for all openings")
                        require(int(args[1])==v,"stale version: read again")
                        require(cmd=="propose" or v>0,"no proposal")
                    require(cmd!="agree" or who not in votes,"already approved; wait")
                    require(len(args)==(3 if cmd in ("object","propose") else 2),"wrong arguments")
                    body = "" if cmd=="agree" else args[-1]
                    if cmd=="propose": v+=1
                require(cmd=="agree" or 0<len(body.strip())<=1200,"empty or oversized message")
                r = dict(kind=cmd,name=who,version=v,body=body)
                print(json.dumps(r),file=f); f.flush()
                print("posted",len(rs)+1,state(h,rs+[r])[2])
                return
        if cmd=="html":
            print(render(h,rs)); return
        cursor=int(args[0]) if args else 0
        require(0<=cursor<=len(rs),"invalid cursor")
        if cmd!="wait" or len(rs)>cursor or status!="OPEN" or time.monotonic()>=limit:
            print(h["question"])
            if cmd == "read" and not cursor:
                print("Seats:", ", ".join(h["members"]))
            for i,r in enumerate(rs[cursor:],cursor+1):
                print(f"#{i} {r['name']} {r['kind']} v{r['version']}: {r['body']}")
            print(status,f"v{v}","votes",sorted(votes),"cursor",len(rs));return
        time.sleep(.25)


if __name__=="__main__":
    try:
        main(sys.argv[1:])
    except (OSError, IndexError, ValueError) as err:
        sys.exit(str(err) or "invalid arguments")
