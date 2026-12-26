"""Universal Code Intelligence Engine. Code is only read, never executed."""
import ast, io, re, zipfile

LANGS = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".java": "Java",
         ".kt": "Kotlin", ".html": "HTML", ".css": "CSS"}
PATTERNS = {
    "JavaScript": r"\bfunction\s+(\w+)|\b(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>",
    "TypeScript": r"\bfunction\s+(\w+)|\b(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>",
    "Kotlin": r"\bfun\s+(\w+)",
}
MAX_FILES, MAX_BYTES = 500, 1_000_000


def analyze_file(name, source):
    ext = "." + name.rsplit(".", 1)[-1].lower()
    lang = LANGS.get(ext)
    if not lang:
        return None
    result = {"file": name, "language": lang, "lines": len(source.splitlines()),
              "functions": [], "syntax": "not checked"}
    if lang == "Python":
        try:
            tree = ast.parse(source)
            result["functions"] = [n.name for n in ast.walk(tree)
                                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            result["syntax"] = "ok"
        except (SyntaxError, ValueError, RecursionError) as e:
            result["syntax"] = f"error: line {getattr(e, 'lineno', '?')}"
    elif lang in PATTERNS:
        result["functions"] = [next(g for g in m.groups() if g)
                               for m in re.finditer(PATTERNS[lang], source)]
    return result


def analyze_zip(data):
    files, skipped = [], 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = [i for i in z.infolist() if not i.is_dir()]
        for info in entries[:MAX_FILES]:
            if info.file_size > MAX_BYTES:
                skipped += 1
                continue
            try:
                text = z.read(info).decode("utf-8")
            except (UnicodeDecodeError, RuntimeError, NotImplementedError, zipfile.BadZipFile):
                skipped += 1
                continue
            r = analyze_file(info.filename, text)
            if r:
                files.append(r)
            else:
                skipped += 1
        skipped += max(0, len(entries) - MAX_FILES)
    return {"files": files, "skipped": skipped}
