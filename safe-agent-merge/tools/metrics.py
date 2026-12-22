#!/usr/bin/env python3
DESCRIPTION = "自分のPRのマージ数・取り消し数・マージ後に同じ所を直した fix のPR数を、gh で読むだけで数える。数え方は ../gate-a-measure.md。"
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from collections import defaultdict

LOCAL_REPOS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repos.local.txt")
JST = dt.timezone(dt.timedelta(hours=9))

NOT_SAME_PLACE_PATTERNS = [
    r"(^|/)package-lock\.json$",
    r"(^|/)pnpm-lock\.yaml$",
    r"(^|/)yarn\.lock$",
    r"(^|/)go\.sum$",
    r"(^|/)go\.mod$",
    r"\.snap$",
    r"(^|/)CHANGELOG\.md$",
    r"(^|/)package\.json$",
    r"(^|/)i18n/",
    r"\.(test|spec)\.[jt]sx?$",
    r"(^|/)__tests__/",
    r"_test\.go$",
    r"(^|/)testdata/",
    r"(^|/)locales?/",
]
NOT_SAME_PLACE = [re.compile(p) for p in NOT_SAME_PLACE_PATTERNS]

FIX_TITLE = re.compile(r"^\s*fix(\([^)]*\))?!?\s*:", re.I)
REVERT_TITLE = re.compile(r"^\s*revert\b", re.I)

QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 20, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        number title body url createdAt mergedAt
        author { login }
        mergeCommit { oid }
        files(first: 100) { totalCount nodes { path } }
        commits(first: 100) { nodes { commit { oid } } }
      }
    }
  }
}
"""


def gh_json(args, tries=4):
    for i in range(tries):
        r = subprocess.run(["gh", *args], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout) if r.stdout.strip() else None
        if i == tries - 1:
            raise RuntimeError(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()[:300]}")
        time.sleep(3 * (i + 1))


CACHE_DIR = None


def search_prs(q):
    if CACHE_DIR:
        import hashlib
        path = os.path.join(CACHE_DIR, hashlib.sha1(q.encode()).hexdigest() + ".json")
        if os.path.exists(path):
            return json.load(open(path))
        prs = _search_prs(q)
        os.makedirs(CACHE_DIR, exist_ok=True)
        json.dump(prs, open(path, "w"))
        return prs
    return _search_prs(q)


SEARCH_LIMIT = 1000


class TooManyResults(Exception):
    pass


def _search_prs(q):
    prs, cursor = [], None
    while True:
        args = ["api", "graphql", "-f", f"query={QUERY}", "-f", f"q={q}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        data = gh_json(args)["data"]["search"]
        if data["issueCount"] > SEARCH_LIMIT:
            raise TooManyResults(f"GitHub の検索は{SEARCH_LIMIT}件までしか返さないため、数えきれません（{data['issueCount']}件）: {q}")
        prs += [n for n in data["nodes"] if n]
        if not data["pageInfo"]["hasNextPage"]:
            break
        cursor = data["pageInfo"]["endCursor"]
    return prs


def search_merged_prs_between(base_q, first_second, last_second):
    try:
        return search_prs(f"{base_q} merged:{first_second:%Y-%m-%dT%H:%M:%SZ}..{last_second:%Y-%m-%dT%H:%M:%SZ}")
    except TooManyResults as e:
        if first_second == last_second:
            sys.exit(str(e))
    half = dt.timedelta(seconds=int((last_second - first_second).total_seconds()) // 2)
    middle = first_second + half
    return (search_merged_prs_between(base_q, first_second, middle)
            + search_merged_prs_between(base_q, middle + dt.timedelta(seconds=1), last_second))


def search_merged_prs_by_day(base_q, first_day, last_day):
    prs, day = [], first_day - dt.timedelta(days=1)
    while day <= last_day + dt.timedelta(days=1):
        midnight = dt.datetime.combine(day, dt.time(), dt.timezone.utc)
        prs += search_merged_prs_between(base_q, midnight, midnight + dt.timedelta(days=1, seconds=-1))
        day += dt.timedelta(days=1)
    return prs


def parse_ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def files_of(pr, hubs=frozenset()):
    return {f["path"] for f in pr["files"]["nodes"]
            if f["path"] not in hubs and not any(p.search(f["path"]) for p in NOT_SAME_PLACE)}


def files_most_prs_touch(prs, share):
    count = defaultdict(int)
    for p in prs:
        for f in {f["path"] for f in p["files"]["nodes"]}:
            count[f] += 1
    floor = max(3, share * len(prs))
    return frozenset(f for f, n in count.items() if n >= floor)


def mentions_pr(text, repo, number):
    if not text:
        return False
    owner_repo = re.escape(repo)
    pats = [
        rf"(?<![\w/#])#{number}(?!\d)",
        rf"{owner_repo}#{number}(?!\d)",
        rf"github\.com/{owner_repo}/pull/{number}(?!\d)",
    ]
    return any(re.search(p, text) for p in pats)


def revert_commits_on_default_branch(repo, since, as_of):
    commits = gh_json(["api", "--paginate", "--slurp",
                       f"repos/{repo}/commits?since={since.isoformat()}&until={as_of.isoformat()}&per_page=100"])
    flat = [c for page in commits for c in page]
    found = []
    for c in flat:
        m = re.search(r"This reverts commit ([0-9a-f]{7,40})", c["commit"]["message"])
        if m:
            found.append({"sha": c["sha"], "reverts": m.group(1), "date": c["commit"]["committer"]["date"],
                          "message": c["commit"]["message"].splitlines()[0]})
    return found


def analyze(repo, author, since, until, as_of, followup_days, hub_share):
    first_day = since.astimezone(dt.timezone.utc).date()
    originals = search_merged_prs_by_day(f"repo:{repo} is:pr is:merged author:{author}",
                                         first_day, until.astimezone(dt.timezone.utc).date())
    originals = [p for p in originals if since <= parse_ts(p["mergedAt"]) <= until]
    later = search_merged_prs_by_day(f"repo:{repo} is:pr is:merged", first_day, as_of.astimezone(dt.timezone.utc).date())
    later = [q for q in later if since <= parse_ts(q["mergedAt"]) <= as_of]
    hubs = files_most_prs_touch(later, hub_share)
    commit_to_pr = {}
    for p in originals:
        if p["mergeCommit"]:
            commit_to_pr[p["mergeCommit"]["oid"]] = p["number"]
        for c in p["commits"]["nodes"]:
            commit_to_pr[c["commit"]["oid"]] = p["number"]

    def pr_for_sha(sha):
        for full, n in commit_to_pr.items():
            if full.startswith(sha):
                return n
        return None

    by_number = {p["number"]: p for p in originals}

    def commits_inside_pr(n):
        p = by_number[n]
        return {c["commit"]["oid"] for c in p["commits"]["nodes"]}

    reverted = defaultdict(list)
    for q in later:
        if q["number"] in by_number:
            continue
        text = f"{q['title']}\n{q['body'] or ''}"
        is_revert = REVERT_TITLE.search(q["title"]) or re.search(r"This reverts commit|^Reverts \S+#\d+", q["body"] or "", re.M)
        if not is_revert:
            continue
        hit = {p["number"] for p in originals if mentions_pr(text, repo, p["number"])}
        hit |= {pr_for_sha(sha) for sha in re.findall(r"This reverts commit ([0-9a-f]{7,40})", q["body"] or "")} - {None}
        for n in hit:
            reverted[n].append(f"PR #{q['number']}")
    for c in revert_commits_on_default_branch(repo, since, as_of):
        n = pr_for_sha(c["reverts"])
        if not n:
            continue
        if any(oid.startswith(c["sha"]) or c["sha"].startswith(oid) for oid in commits_inside_pr(n)):
            continue
        if parse_ts(c["date"]) <= parse_ts(by_number[n]["mergedAt"]):
            continue
        reverted[n].append(f"commit {c['sha'][:7]}")

    def brief(q, **extra):
        return {"number": q["number"], "title": q["title"], "url": q["url"], "mergedAt": q["mergedAt"],
                "author": q["author"]["login"] if q["author"] else None, **extra}

    orig_files = {p["number"]: files_of(p, hubs) for p in originals}
    a_by_orig = defaultdict(list)
    b_by_orig = defaultdict(list)
    for q in later:
        if q["number"] in by_number and not FIX_TITLE.search(q["title"]):
            continue
        if not FIX_TITLE.search(q["title"]):
            continue
        qm = parse_ts(q["mergedAt"])
        qf = files_of(q, hubs)
        text = f"{q['title']}\n{q['body'] or ''}"
        cands = []
        for p in originals:
            pm = parse_ts(p["mergedAt"])
            if p["number"] == q["number"] or not (pm < qm <= pm + dt.timedelta(days=followup_days)):
                continue
            shared = orig_files[p["number"]] & qf
            if shared:
                cands.append((pm, p["number"], sorted(shared)))
            if mentions_pr(text, repo, p["number"]):
                b_by_orig[p["number"]].append(brief(q))
        if cands:
            _, n, shared = max(cands)
            a_by_orig[n].append(brief(q, shared=shared[:5], shared_count=len(shared),
                                     other_candidates=[c[1] for c in cands if c[1] != n]))

    rows = []
    for p in sorted(originals, key=lambda x: x["number"]):
        merged = parse_ts(p["mergedAt"])
        rows.append({
            "number": p["number"], "title": p["title"], "url": p["url"], "mergedAt": p["mergedAt"],
            "files_truncated": p["files"]["totalCount"] > 100,
            "window_complete": merged + dt.timedelta(days=followup_days) <= as_of,
            "reverted_by": reverted.get(p["number"], []),
            "A_same_file_fix": a_by_orig.get(p["number"], []),
            "B_reference_fix": b_by_orig.get(p["number"], []),
        })
    return rows, sorted(hubs)


def summarize(repo, rows):
    n = len(rows)
    pct = lambda x: f"{(100 * x / n):.0f}%" if n else "-"
    rev = sum(1 for r in rows if r["reverted_by"])
    a_orig = sum(1 for r in rows if r["A_same_file_fix"])
    a_prs = len({h["number"] for r in rows for h in r["A_same_file_fix"]})
    b_orig = sum(1 for r in rows if r["B_reference_fix"])
    b_prs = len({h["number"] for r in rows for h in r["B_reference_fix"]})
    return {"repo": repo, "merged": n, "reverted": rev, "reverted_pct": pct(rev),
            "A_fix_prs": a_prs, "A_originals": a_orig, "A_pct": pct(a_orig),
            "B_fix_prs": b_prs, "B_originals": b_orig, "B_pct": pct(b_orig),
            "window_incomplete": sum(1 for r in rows if not r["window_complete"])}


def parse_jst(value, end_of_day=False):
    has_time = "T" in value or " " in value
    t = dt.datetime.fromisoformat(value)
    if t.tzinfo is None:
        t = t.replace(tzinfo=JST)
    if end_of_day and not has_time:
        t += dt.timedelta(days=1)
    return t


def read_repos_file(path):
    with open(path) as f:
        return [line.strip() for line in f if line.strip() and not line.lstrip().startswith("#")]


def resolve_repos(args):
    if args.repos:
        return args.repos
    path = args.repos_file or LOCAL_REPOS_FILE
    if not os.path.exists(path):
        sys.exit(f"対象のリポジトリがありません。--repos owner/repo を渡すか、{path} に owner/repo を1行に1つ書いてください（見本は repos.example.txt）。")
    repos = read_repos_file(path)
    if not repos:
        sys.exit(f"{path} にリポジトリが書かれていません。")
    return repos


def main():
    ap = argparse.ArgumentParser(description=DESCRIPTION)
    ap.add_argument("--repos", nargs="*", help="owner/repo を並べる。無ければ --repos-file を読む")
    ap.add_argument("--repos-file", help="owner/repo を1行に1つ書いたファイル。既定はこのファイルと同じ場所の repos.local.txt（# で始まる行は読まない）")
    ap.add_argument("--author", default=None, help="元のPRを出したアカウント。既定は gh api user のログイン")
    ap.add_argument("--days", type=int, default=30, help="今日から何日さかのぼるか（--since が無い時）")
    ap.add_argument("--since", help="YYYY-MM-DD か YYYY-MM-DDTHH:MM（時刻帯が無ければ JST）")
    ap.add_argument("--until", help="YYYY-MM-DD（この日を含む）か YYYY-MM-DDTHH:MM（時刻帯が無ければ JST）")
    ap.add_argument("--as-of", help="この時点より後にマージしたPRを見ない。過去に出した数を出し直す時に使う。既定は今")
    ap.add_argument("--followup-days", type=int, default=14, help="後追いの fix を待つ日数")
    ap.add_argument("--hub-share", type=float, default=0.05, help="期間中のPRのこの割合以上が触るファイルは「同じ所」の判定から外す")
    ap.add_argument("--json", help="明細を JSON で書き出すパス")
    ap.add_argument("--cache-dir", help="検索結果を置いて、同じ期間の2回目以降を速くする（数え方を試す時用）")
    args = ap.parse_args()
    global CACHE_DIR
    CACHE_DIR = args.cache_dir

    repos = resolve_repos(args)
    now = dt.datetime.now(dt.timezone.utc)
    as_of = parse_jst(args.as_of) if args.as_of else now
    author = args.author or gh_json(["api", "user"])["login"]
    since = parse_jst(args.since) if args.since else now - dt.timedelta(days=args.days)
    until = parse_jst(args.until, end_of_day=True) if args.until else now

    detail, table = {}, []
    for repo in repos:
        print(f"... {repo}", file=sys.stderr)
        rows, hubs = analyze(repo, author, since, until, as_of, args.followup_days, args.hub_share)
        detail[repo] = {"hub_files": hubs, "rows": rows}
        table.append(summarize(repo, rows))

    print(f"# PR（author:{author}）マージ {since.astimezone(JST):%Y-%m-%d %H:%M} 〜 {until.astimezone(JST):%Y-%m-%d %H:%M} JST・後追いは{args.followup_days}日・{as_of.astimezone(JST):%Y-%m-%d %H:%M} 時点")
    print()
    print(f"| リポジトリ | マージ | 取り消し | 同じ所を直した fix のPR（案A） | うち直された元のPR | 参考：元のPRを参照した fix（案B） | 後追い{args.followup_days}日が未完の元のPR |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    keys = ("merged", "reverted", "A_fix_prs", "A_originals", "B_fix_prs", "B_originals", "window_incomplete")
    tot = defaultdict(int)
    rows_out = [(t["repo"], t) for t in table]
    for t in table:
        for k in keys:
            tot[k] += t[k]
    rows_out.append(("合計", tot))
    for name, t in rows_out:
        m = t["merged"]
        p = lambda x: f"{100 * x / m:.0f}%" if m else "-"
        print(f"| {name} | {m} | {t['reverted']} ({p(t['reverted'])}) | {t['A_fix_prs']} | {t['A_originals']} ({p(t['A_originals'])}) "
              f"| {t['B_fix_prs']}（元 {t['B_originals']}） | {t['window_incomplete']} |")

    if args.json:
        with open(args.json, "w") as f:
            json.dump({"author": author, "since": since.isoformat(), "until": until.isoformat(), "as_of": as_of.isoformat(),
                       "followup_days": args.followup_days, "summary": table, "detail": detail}, f, ensure_ascii=False, indent=2)
        print(f"\n明細: {args.json}", file=sys.stderr)


if __name__ == "__main__":
    main()
