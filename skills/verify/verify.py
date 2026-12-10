#!/usr/bin/env python3
"""Generic /verify generator: run suites from verify.json, regenerate <topic>/verification.md.
Stdlib only; run with python3 -I."""
import argparse, datetime, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET

warnings = []
STATES = ("passed", "failed", "error", "skipped")


def expand(s):
    return os.path.expanduser(os.path.expandvars(s))


def read(path, label, rel):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        warnings.append(f"missing input file: {rel(path)} ({label})")
        return None


def parse_decisions(text):
    decs = {}
    cur = None
    for line in (text or "").splitlines():
        m = re.match(r"###\s+D(\d+)\s+[—-]\s+(.*)", line)
        if m:
            cur = int(m.group(1))
            title = m.group(2)
            rep = re.search(r"\(replaced by D(\d+)\)", title)
            decs[cur] = {"title": re.sub(r"\s*\(.*", "", title).strip(),
                         "replaced": int(rep.group(1)) if rep else None, "verify": ""}
            continue
        if line.startswith("## "):
            cur = None
        if cur is not None:
            m = re.match(r"-\s+\*\*Verify:\*\*\s*(.*)", line)
            if m:
                decs[cur]["verify"] = m.group(1).strip()
    return decs


def decision_ids(name):
    n = name.split("/")[-1].split("::")[-1]
    n = re.sub(r"\(.*", "", n).strip().lower()
    n = re.sub(r"^test_?", "", n)
    ids = []
    for tok in n.split("_"):
        m = re.fullmatch(r"d(\d+)", tok)
        if not m:
            break
        ids.append(int(m.group(1)))
    return ids


def short(name):
    n = name.split("::")[-1].split("/")[-1]
    return re.sub(r"\(\)$", "", n)


def parse_live(text):
    rows = []
    for line in (text or "").splitlines():
        if not re.match(r"\|\s*L\d+\s*\|", line):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 5:
            continue
        res = "✅" if "✅" in c[4] else "❌" if "❌" in c[4] else "⚠️"
        rows.append({"id": c[0], "decs": [int(x) for x in re.findall(r"D(\d+)", c[2])], "result": res})
    return rows


# ---- result parsers: each returns (dict name->state, source) ; may append warnings ----

def pytest_lines(log):
    res = {}
    for m in re.finditer(r"^(?:(PASSED|FAILED|ERROR|SKIPPED)\s+(\S+::\S+)|(\S+::\S+)\s+(PASSED|FAILED|ERROR|SKIPPED))",
                         log, re.M):
        if m.group(1):
            res[m.group(2)] = m.group(1).lower()
        else:
            res[m.group(3)] = m.group(4).lower()
    return res


def parse_pytest(path, sname, rel):
    log = read(path, f"{sname} results", rel)
    if log is None:
        return {}, None
    res = pytest_lines(log)
    if not res:
        warnings.append(f"{sname} results: no PASSED/FAILED lines found in {rel(path)} (was -rA used?)")
        return {}, None
    return res, os.path.basename(path)


def parse_ha_autotest(path, sname, rel):
    log = read(path, f"{sname} results", rel)
    if log is None:
        return {}, None
    res = {}
    for m in re.finditer(r'@@HA_AUTOTEST@@(\{.*\})', log):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if d.get("type") == "test" and d.get("state") in STATES:
            res[d["id"]] = d["state"]
    if not res:
        res = pytest_lines(log)
    if not res:
        warnings.append(f"{sname} results: no per-test lines found in {rel(path)}")
        return {}, None
    return res, os.path.basename(path)


def parse_junit(path, sname, rel):
    if not os.path.exists(path):
        warnings.append(f"missing input file: {rel(path)} ({sname} results)")
        return {}, None
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as e:
        warnings.append(f"{sname} results: cannot read JUnit XML ({e})")
        return {}, None
    res = {}
    for tc in root.iter("testcase"):
        name = (tc.get("classname") or "") + "::" + (tc.get("name") or "")
        if tc.find("failure") is not None:
            st = "failed"
        elif tc.find("error") is not None:
            st = "error"
        elif tc.find("skipped") is not None:
            st = "skipped"
        else:
            st = "passed"
        res[name] = st
    if not res:
        warnings.append(f"{sname} results: JUnit XML contains no test cases")
        return {}, None
    return res, os.path.basename(path)


def xc_walk(nodes, out):
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        if n.get("nodeType") == "Test Case" and "name" in n:
            out[n.get("nodeIdentifier") or n["name"]] = (n["name"], str(n.get("result", "")).lower())
        xc_walk(n.get("children") or n.get("testNodes"), out)


def xc_legacy_walk(o, out):
    if isinstance(o, dict):
        if (o.get("_type") or {}).get("_name") == "ActionTestMetadata":
            name = (o.get("name") or {}).get("_value", "")
            out[name] = (name, (o.get("testStatus") or {}).get("_value", "").lower())
        for v in o.values():
            xc_legacy_walk(v, out)
    elif isinstance(o, list):
        for v in o:
            xc_legacy_walk(v, out)


def run_xc(args, env):
    r = subprocess.run(["xcrun", "xcresulttool"] + args, capture_output=True, text=True, env=env, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout)


def parse_xcresult(path, sname, rel, env=None):
    if not os.path.exists(path):
        warnings.append(f"missing input file: {rel(path)} ({sname} results)")
        return {}, None
    env = dict(os.environ, **(env or {}))
    tests, errs = {}, []
    for label, args, fn in (
        ("xcresulttool get test-results tests", ["get", "test-results", "tests", "--path", path],
         lambda d: xc_walk(d.get("testNodes", []), tests)),
        ("xcresulttool get --legacy --format json", ["get", "--legacy", "--format", "json", "--path", path],
         lambda d: xc_legacy_walk(d, tests)),
    ):
        try:
            fn(run_xc(args, env))
        except Exception as e:
            errs.append(f"{label}: {e}")
            continue
        if tests:
            res = {}
            for name, st in tests.values():
                res[name] = "passed" if st in ("passed", "success") else (
                    "skipped" if st in ("skipped", "expected failure") else "failed")
            return res, label
    warnings.append(f"{sname} results: could not read xcresult (" + "; ".join(errs) + ")" if errs
                    else f"{sname} results: xcresult contains no test cases")
    return {}, None


PARSERS = {"ha-autotest": parse_ha_autotest, "pytest": parse_pytest, "junit": parse_junit}

TAG = re.compile(r"(?<![\w@])@D(\d+)\b")


def scan_code(root, patterns, rel):
    """Return {decision id: [path:line, ...]} for @D<n> tags in files matching the globs."""
    import glob
    tags, seen = {}, set()
    for pat in patterns:
        files = sorted(glob.glob(os.path.join(root, expand(pat)), recursive=True))
        if not files:
            warnings.append(f"code glob matches no files: {pat}")
        for path in files:
            if path in seen or not os.path.isfile(path):
                continue
            seen.add(path)
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    for i, line in enumerate(f, 1):
                        for m in TAG.finditer(line):
                            tags.setdefault(int(m.group(1)), []).append(f"{rel(path)}:{i}")
            except OSError:
                warnings.append(f"cannot read code file: {rel(path)}")
    return tags, len(seen)


def git_info(root):
    try:
        h = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        if not h:
            return "unknown"
        d = subprocess.run(["git", "-C", root, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
        return f"tested at commit {h}" + (" + uncommitted changes" if d else "")
    except OSError:
        return "unknown"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--no-run", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--config")
    ap.add_argument("--out")
    a = ap.parse_args()

    topic = os.path.abspath(a.topic)
    cfg_path = os.path.abspath(a.config) if a.config else os.path.join(topic, "verify.json")
    out_path = os.path.abspath(a.out) if a.out else os.path.join(topic, "verification.md")
    notes = []
    cfg = None
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, encoding="utf-8") as f:
                cfg = json.load(f)
        except (OSError, ValueError) as e:
            warnings.append(f"cannot read verify.json ({e})")
    if cfg is None:
        cfg = {}
        notes.append("No verify.json for this topic: no automated tests were run or read; "
                     "statuses come from decisions.md and live-checks.md only.")
    root = os.path.abspath(os.path.join(topic, expand(cfg.get("project_root", "."))))
    rel = lambda p: os.path.relpath(p, root)
    P = lambda p: p if os.path.isabs(expand(p)) else os.path.join(root, expand(p))
    P = lambda p: os.path.normpath(os.path.join(root, expand(p)))  # join keeps absolute p as is

    decs = parse_decisions(read(os.path.join(topic, "decisions.md"), "decisions", lambda p: os.path.relpath(p, topic)))
    live_path = os.path.join(topic, "live-checks.md")
    live = parse_live(read(live_path, "live checks", lambda p: os.path.relpath(p, topic))) \
        if os.path.exists(live_path) else []

    suites = cfg.get("suites") or []
    suite_info = []  # (name, results, source, exit)
    for s in suites:
        sname = s.get("name", "suite")
        rc = None
        if not a.no_run and s.get("run"):
            env = dict(os.environ, **{k: expand(str(v)) for k, v in (s.get("env") or {}).items()})
            print(f"== {sname}: {s['run']}", flush=True)
            try:
                rc = subprocess.run(s["run"], shell=True, cwd=P(s.get("cwd", ".")), env=env).returncode
            except OSError as e:
                warnings.append(f"{sname}: could not run suite ({e})")
                rc = -1
            if rc:
                warnings.append(f"{sname}: run command exited with {rc}")
        r = s.get("results") or {}
        typ, path = r.get("type"), P(r.get("path", ""))
        try:
            if typ == "xcresult":
                res, src = parse_xcresult(path, sname, rel, {k: expand(str(v)) for k, v in (s.get("env") or {}).items()})
            elif typ in PARSERS:
                res, src = PARSERS[typ](path, sname, rel)
            else:
                warnings.append(f"{sname}: unknown results type {typ!r}")
                res, src = {}, None
        except Exception as e:
            warnings.append(f"{sname} results: parser failed ({e})")
            res, src = {}, None
        suite_info.append((sname, res, src, rc))

    meta = []
    for label, spec in (cfg.get("meta") or {}).items():
        try:
            with open(P(spec["json"]), encoding="utf-8") as f:
                val = json.load(f).get(spec["key"], "unknown")
        except (OSError, ValueError, KeyError):
            val = "unknown"
            warnings.append(f"missing input file: {spec.get('json')} (meta {label})")
        meta.append(f"- {label}: {val}")

    by_dec = {n: [] for n in decs}
    for sname, res, _src, _rc in suite_info:
        for name, st in sorted(res.items()):
            ids = decision_ids(name)
            sn = short(name)
            if not ids or ids == [0]:
                warnings.append(f"{sname} test without decision id or d0: {sn}")
            for i in ids:
                if i == 0:
                    continue
                if i not in decs:
                    warnings.append(f"{sname} test {sn} tagged unknown decision D{i}")
                elif decs[i]["replaced"]:
                    warnings.append(f"{sname} test {sn} tagged retired decision D{i} (replaced by D{decs[i]['replaced']})")
                    by_dec[i].append((sname, sn, st))
                else:
                    by_dec[i].append((sname, sn, st))
    code_globs = cfg.get("code") or []
    code_tags, code_files = scan_code(root, code_globs, rel) if code_globs else ({}, 0)
    for i, locs in sorted(code_tags.items()):
        if i not in decs:
            warnings.append(f"code tag @D{i} names unknown decision: {', '.join(locs)}")
        elif decs[i]["replaced"]:
            warnings.append(f"code tag of retired decision @D{i} (replaced by D{decs[i]['replaced']}): {', '.join(locs)}")
    live_by = {n: [] for n in decs}
    for r in live:
        for i in r["decs"]:
            if i in decs:
                live_by[i].append(r)
            else:
                warnings.append(f"live check {r['id']} names unknown decision D{i}")

    counts = {"✅": 0, "❌": 0, "⚠️ open": 0, "inspection": 0, "retired": 0, "❗ no evidence": 0}
    rows, untagged = [], []
    for n in sorted(decs):
        d = decs[n]
        tests, lv = by_dec[n], live_by[n]
        passed = [t for t in tests if t[2] == "passed"]
        failing = [t for t in tests if t[2] in ("failed", "error")]
        verify = d["verify"]
        retired = d["replaced"] is not None or verify.lower().startswith("retired")
        if retired:
            status = "retired"
        elif failing or any(r["result"] == "❌" for r in lv):
            status = "❌"
        elif "by inspection" in verify.lower() and not tests:
            status = "inspection"
        elif (passed or any(r["result"] == "✅" for r in lv)) and any(r["result"] == "⚠️" for r in lv):
            status = "⚠️ open"
        elif passed or any(r["result"] == "✅" for r in lv):
            status = "✅"
        elif lv:
            status = "⚠️ open"
        else:
            status = "❗ no evidence"
        if not retired and "auto:" in verify.lower():
            missing = [sn for sn, _r, _s, _c in suite_info
                       if f"{sn.lower()} tests" in verify.lower() and not any(t[0] == sn for t in tests)]
            if not tests:
                missing = missing or ["automated"]
                if status == "✅":
                    status = "⚠️ open"
            for sn in missing:
                warnings.append(f"D{n} Verify says auto but no {sn} test results found")
        if status == "❗ no evidence":
            warnings.insert(0, f"D{n} has no evidence")
        counts[status] += 1
        names = []
        for sname, _r, _s, _c in suite_info:
            ts = [t for t in tests if t[0] == sname]
            if ts:
                p = sum(1 for t in ts if t[2] == "passed")
                names.append(f"{sname} {p}/{len(ts)}: " + ", ".join(
                    ("**" + t[1] + " (FAIL)**") if t[2] in ("failed", "error") else t[1] for t in ts))
        auto = "<br>".join(names) or "-"
        livecell = " ".join(f"{r['id']}{r['result']}" for r in lv) or "-"
        row = f"| D{n} {d['title']} | {status} | {auto} | {livecell} | "
        if code_globs:
            locs = code_tags.get(n, [])
            row += (", ".join(locs[:4]) + (f" +{len(locs) - 4}" if len(locs) > 4 else "") if locs else "-") + " | "
            if not locs and not retired:
                untagged.append(f"D{n}")
        rows.append(row + f"{verify.replace('|', '/')} |")

    title = "Topic"
    try:
        with open(os.path.join(topic, "decisions.md"), encoding="utf-8") as f:
            m = re.match(r"#\s+(.*?)(?::\s*decisions)?\s*$", f.readline())
            title = m.group(1) if m else os.path.basename(topic)
    except OSError:
        title = os.path.basename(topic)

    out = [f"# {title}: verification (generated by /verify, do not edit)\n",
           f"- Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
           f"- Commit: {git_info(root)}"]
    out += meta
    for sname, res, src, rc in suite_info:
        t = len(res)
        p = sum(1 for s in res.values() if s == "passed")
        f_ = sum(1 for s in res.values() if s in ("failed", "error"))
        extra = f", run exit {rc}" if rc is not None else ""
        out.append(f"- {sname} tests: {t} total, {p} passed, {f_} failed (source: {src or 'none'}{extra})")
    if code_globs:
        out.append(f"- Code tags: {sum(len(v) for v in code_tags.values())} @D tags in {code_files} files"
                   + (f"; active decisions without a tag (older code is tagged when touched): {', '.join(untagged)}"
                      if untagged else ""))
    out += [f"- Note: {x}" for x in notes]
    if code_globs:
        out += ["\n## Decisions\n", "| Decision | Status | Automated (passed/total) | Live | Code | Verify line |",
                "|---|---|---|---|---|---|"]
    else:
        out += ["\n## Decisions\n", "| Decision | Status | Automated (passed/total) | Live | Verify line |", "|---|---|---|---|---|"]
    out += rows
    out.append("\n## Warnings\n")
    out += [f"- {w}" for w in warnings] or ["- none"]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"D: {counts['✅']} ✅ · {counts['❌']} ❌ · {counts['⚠️ open']} ⚠️ · {counts['inspection']} inspection · "
          f"{counts['retired']} retired · {counts['❗ no evidence']} no evidence · warnings {len(warnings)}")
    return 1 if a.strict and counts["❌"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:
        print(f"verify failed: {e}")
        sys.exit(0)
