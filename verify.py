"""Reproduce the finite checks for A006624 from a clean source tree."""
import argparse
import ast
import contextlib
import hashlib
import io
from itertools import combinations
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PAPER = ROOT / "paper/A006624_v3.tex"
FORMAL = ROOT / "formal"
MANIFEST = ROOT / "checks.sha256"


def require(ok, item):
    if not ok:
        raise SystemExit("FAIL: " + str(item))


def integrity():
    expected = {}
    require(MANIFEST.is_file() and not MANIFEST.is_symlink(), "manifest")
    for line in MANIFEST.read_text("ascii").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(m and m[2] not in expected, line)
        expected[m[2]] = m[1]
    actual = {}

    def visit(folder):
        for p in folder.iterdir():
            key = p.relative_to(ROOT).as_posix()
            require(not p.is_symlink(), key)
            if p == MANIFEST or (key == ".git" and p.is_dir()):
                continue
            if p.is_dir():
                require(any(k.startswith(key + "/") for k in expected), key)
                visit(p)
            else:
                require(p.is_file(), key)
                actual[key] = hashlib.sha256(p.read_bytes()).hexdigest()

    visit(ROOT)
    require(expected and actual == expected,
            sorted(k for k in actual.keys() | expected.keys()
                   if actual.get(k) != expected.get(k)))
    print("Inventory and SHA-256 verified")


def check_data():
    # A006624 revision 24, then Kay A.3 in (row count, column count) order.
    terms = [9, 14, 20, 27, 33, 41, 49, 57]
    terms += [w + 1 for w in (64, 74, 84, 93)]
    blocks = re.findall(r"\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}",
                        PAPER.read_text("utf-8"), re.S)
    require(len(blocks) == 3, "two matrices and one listing")
    raw = (ROOT / "data/a006624.txt").read_bytes()
    require(raw.endswith(b"\n\n") and not raw.endswith(b"\n\n\n") and b"\r" not in raw,
            "matrix file endings")
    groups = raw.decode("ascii")[:-2].split("\n\n")
    require(len(groups) == 3 and all(s.startswith("# ") for s in groups[0].splitlines()),
            "matrix file format")
    for n, weight, module, block in [(14, 102, "Bounds624", blocks[0]),
                                     (15, 113, "Eighteen", blocks[2])]:
        head, *rows = groups[n-13].splitlines()
        require(head == f"{n} {weight+1} {weight}" and rows == block.splitlines(), head)
        require(len(rows) == n and all(len(r) == n+3 and set(r) <= set("01")
                                       for r in rows), "matrix dimensions")
        supports = [[j for j, c in enumerate(r, 1) if c == "1"] for r in rows]
        lean = (FORMAL / (module + ".lean")).read_text("utf-8")
        literal = lean.split("List (List Nat) := ")[1].split("def ")[0].strip()
        require(ast.literal_eval(literal) == supports, module)
        require(sum(map(len, supports)) == weight, "matrix weight")
        require(all(sum(all(r[j] == "1" for j in q) for r in rows) <= 1
                    for q in combinations(range(n+3), 4)), "common four-set")
        terms.append(weight+1)
        if n == 14:
            require((ROOT / "src/w102.txt").read_bytes() == block.encode(), "w102")
        else:
            for removed, w in [((), 113), ((2,), 106), ((2,4), 99)]:
                kept = [set(s) for i,s in enumerate(supports, 1) if i not in removed]
                require(sum(map(len, kept)) == w and
                        max(len(x & y) for x,y in combinations(kept, 2)) == 3, removed)
    text = "".join(f"{n} {v}\n" for n,v in enumerate(terms, 2)) + "\n"
    require((ROOT / "data/b006624.txt").read_bytes() == text.encode(), "term table")
    print("Terms 2..15, both matrices, Lean supports and deletion weights 113, 106, 99 verified")
    return blocks[1]


def finite(listing):
    result = subprocess.check_output([sys.executable, "-IB", "-c", listing], text=True)
    require(result.splitlines() == ["264 13827 7", "266 13763 8", "265 13784 8",
                                    "216 9216 6", "224 11256 8"], "Table 2")
    print(result, end="")
    # Dynamic minima over 18 columns, independent of the closed formula.
    cost = {0: 0}
    for _ in range(18):
        cost = {l: min(cost[l-x] + x*(x-1)//2 for x in range(l+1) if l-x in cost)
                for l in range(81)}
    require([cost[l] for l in (44,51,58,65,72,73,80)] == [34,48,66,87,108,112,140],
            "pair costs")
    cols = [{(x+t) % 9 for x in block}
            for block in [(0,1,3,4), (0,2,3,7)] for t in range(9)]
    heavy = [{j for j,c in enumerate(cols) if i in c} for i in range(9)]
    require(all(len(s) == 8 for s in heavy) and
            all(len(x & y) == 3 for x,y in combinations(heavy, 2)), "cyclic design")
    require(all(any(len(set(s) & r) > 3 for r in heavy)
                for s in combinations(range(18), 7)), "cyclic extension")
    print("Pair costs and cyclic design verified")


def supplement():
    sys.path.insert(0, str(ROOT / "src"))
    import screen
    original = screen.probe
    calls = []

    def observed(pool, target):
        result, count = original(pool, target)
        calls.append(count)
        return result, count

    screen.probe = observed
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        screen.main()
    sizes = [[0,0], [16,18,22,24], [503], [0,0,90,108,145,162,313,324,331,351],
             [133,135,136,137,144,216,224,264,265,266]]
    def pools(lines):
        return [ast.literal_eval(line[line.index("["):]) for line in lines]
    require(pools(buf.getvalue().splitlines()) == sizes, "screen pools")
    maxima = [max(calls[i:j]) for i,j in [(0,2),(2,6),(6,7),(7,17),(17,27)]]
    require(len(calls) == 27 and maxima == [1,1,748,3295,5086], "screen calls")
    print("27 graphs, maximum calls by profile:", maxima)
    lines = subprocess.check_output([sys.executable, "-IB", str(ROOT / "src/audit.py")],
                                    text=True).splitlines()
    require(len(lines) == 6 and pools(lines[1:4]+lines[5:]) == sizes[:1]+sizes[2:],
            "audit pools")
    match = re.fullmatch(r"six eights 15 Counter\((\{.*\})\)", lines[4])
    require(match and ast.literal_eval(match[1]) == {16:2,18:6,22:5,24:2}, "six eights")
    print("Column enumeration verified, including 15 six-row extensions")


def formal():
    version = subprocess.check_output(["lean", "--version"], cwd=FORMAL, text=True)
    require("version 4.36.0," in version, version)
    print(version.strip())
    for module, names in [("Bounds624", ["auxiliary","mainProfiles","five","tight","rowCap","witness"]),
                          ("Eighteen", ["witness113","cap18","heavy18","deletion18"])]:
        out = subprocess.check_output(["lean", module+".lean"], cwd=FORMAL, text=True)
        expected = []
        for name in names:
            axioms = ("[propext, Quot.sound]" if name in ("rowCap","cap18")
                      else "[propext, Classical.choice, Quot.sound]")
            suffix = ("does not depend on any axioms" if name.startswith("witness")
                      else "depends on axioms: " + axioms)
            expected.append(f"'A006624.{name}' {suffix}")
        require(out.splitlines() == expected, out)
        print(out, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true", help="also check all ten Lean declarations")
    args = parser.parse_args()
    require(sys.version_info >= (3,10), "Python 3.10+ required")
    sys.dont_write_bytecode = True
    integrity()
    finite(check_data())
    supplement()
    if args.lean:
        formal()
    print("PASS: A006624", "including Lean" if args.lean else "(Lean not run)")
