"""Finds names that Unreal refuses although ordinary compilers accept them, without needing Unreal.

  python3 tools/check/names.py            (exit 1 when something is found)

Unreal joins the .cpp files of the module into one, and treats a hidden name as an error (C4456 to C4459). So this looks for
  - a local or parameter with the name of a file-wide variable of ANY .cpp or .inl file
  - a local or parameter with the name of a member of its own class, or of the engine class above it
  - the same file-wide variable or helper type in two files
It reads the text, it is not a compiler: the build on the PC stays the judge.
"""
import collections, glob, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "WhiteoutRoad", "Source", "WhiteoutRoad")
ENGINE = {  # members of the engine classes above ours that are easy to hit
    "UObject": "",
    "AActor": "bHidden Owner Tags Role Instigator Children InputComponent RootComponent NetTag Layers InitialLifeSpan CustomTimeDilation "
              "PrimaryActorTick bReplicates BlueprintCreatedComponents InstanceComponents AttachmentReplication CreationTime",
    "SCompoundWidget": "ChildSlot Clipping Cursor ToolTip Visibility",
    "SWidget": "Clipping Cursor ToolTip Visibility",
}
UP = {"AGameModeBase": "AActor", "AGameMode": "AActor", "APawn": "AActor", "ACharacter": "AActor", "AHUD": "AActor", "APlayerController": "AActor"}
KEY = set("return else delete new throw case goto using typedef namespace class struct enum public private protected template friend if for while switch do operator sizeof break continue static_assert not and or".split())
DECL = re.compile(r"(?:^|[;{}(,])\s*(?:(?:static|const|constexpr|inline|thread_local|mutable|volatile|extern)\s+)*"
                  r"((?:[A-Za-z_]\w*::)*[A-Za-z_]\w*(?:<[^;(){}]*?>)?)(?:\s+const)?(?:(?:\*+&?|&(?!&))\s*(?:const\s+)?|\s+)([A-Za-z_]\w*)\s*(?=[=;,){\[]|:(?!:)|$)")
MORE = re.compile(r",\s*\*?([A-Za-z_]\w*)\s*(?==|,|;|\[|$)")


def clean(t):
    """Blanks comments, texts and preprocessor lines, keeps every line break."""
    keep = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    t = re.sub(r'R"(\w*)\(.*?\)\1"', keep, t, flags=re.S)
    t = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])\'', lambda m: keep(m) if m.group(0)[0] == "/" else '""' + " " * (len(m.group(0)) - 2), t, flags=re.S)
    return re.sub(r"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", keep, t, flags=re.M)


def names(s):
    """Variables declared in one statement (or the inside of a parameter list)."""
    found = []
    for m in DECL.finditer(s):
        if m.group(1).split("::")[0].split("<")[0] in KEY or m.group(2) in KEY: continue
        found.append(m.group(2))
    m = DECL.match(s)
    if m and m.group(1) not in KEY:
        rest, depth, flat = s[m.end():], 0, ""
        for c in rest:
            depth += c in "({[<"
            if not depth: flat += c
            depth -= c in ")}]>" and depth > 0
        found += MORE.findall(flat)
    return found


def walk(text):
    """Yields (line, scope, statement, owner). scope: file, class or code."""
    stack, start, i, par = [], 0, 0, 0
    while i < len(text):
        c = text[i]
        if c == "(": par += 1
        elif c == ")": par -= 1
        if c in "{};" and (par <= 0 or c != ";"):
            s = text[start:i]
            kind = stack[-1][0] if stack else "file"
            owner = next((x[1] for x in reversed(stack) if x[1]), "")
            line = text.count("\n", 0, start + len(s) - len(s.lstrip())) + 1
            if c == "{":
                head = s.strip()
                if kind != "code" and re.match(r"(?:inline\s+)?namespace\b", head): stack.append(("file", ""))
                elif kind != "code" and re.search(r"\b(class|struct)\s+(?:\w+_API\s+)?(\w+)[^()=]*$", head):
                    m = re.search(r"\b(class|struct)\s+(?:\w+_API\s+)?(\w+)", head)
                    b = re.search(r":\s*public\s+(\w+)", head)
                    yield line, "base", b.group(1) if b else "", m.group(2)
                    stack.append(("class", m.group(2)))
                elif kind != "code" and ("(" not in head or re.search(r"=\s*$", head)):
                    if "enum" not in head: yield line, kind, head, owner
                    stack.append(("skip", ""))
                else:
                    m = re.match(r".*?\b(\w+)::~?\w+\s*\(", head, re.S) if kind != "code" else None
                    o = m.group(1) if m else owner
                    yield line, "code", head, o
                    stack.append(("code", o))
                saved = par; stack[-1] += (saved,); par = 0
            else:
                if s.strip(): yield line, kind, s, owner
                if c == "}" and stack: par = stack.pop()[2]
            start = i + 1
        i += 1


files = sorted(glob.glob(os.path.join(ROOT, "*.cpp")) + glob.glob(os.path.join(ROOT, "*.inl")) + glob.glob(os.path.join(ROOT, "*.h")))
wide, members, base, local, bad = collections.defaultdict(set), collections.defaultdict(set), {}, [], set()
for path in files:
    f = os.path.basename(path)
    for line, scope, s, owner in walk(clean(open(path, encoding="utf-8-sig").read())):
        if scope == "base": base[owner] = s
        elif scope == "file" and "(" not in s.split("=")[0]:
            for n in names(s.strip()): wide[n].add((f, line))
        elif scope == "class" and "(" not in s.split("=")[0]:
            s = re.sub(r"^\s*(?:public|private|protected)\s*:", "", s)
            for n in names(s.strip()): members[owner].add(n)
        elif scope == "code":
            for n in names(s.strip()): local.append((f, line, n, owner))
for f, line, n, owner in local:
    if n in wide:
        bad.add(f"{f}:{line}: '{n}' hides the file-wide variable of {sorted(wide[n])[0][0]}:{sorted(wide[n])[0][1]}")
    c = owner
    while c:
        if n in members[c] or n in ENGINE.get(c, "").split():
            bad.add(f"{f}:{line}: '{n}' hides the member of {c}"); break
        c = base.get(c) or UP.get(c)
for n, where in wide.items():
    w = sorted(x for x in where if not x[0].endswith(".h"))
    if len({x[0] for x in w}) > 1: bad.add(f"{w[1][0]}:{w[1][1]}: '{n}' is file-wide in {w[0][0]} too")
print("\n".join(sorted(bad)))
print(f"names {'OK' if not bad else 'NOT OK'} ({len(files)} files, {len(wide)} file-wide, {len(local)} local, {len(bad)} found)")
sys.exit(bool(bad))
