"""AST-level behavior-preserving decoy obfuscation (Paper 3, input end).

Maps to the paper section "Behavior-Preserving Decoy Obfuscation" (sec:decoy).
It hides a quant strategy's sensitive identifiers, numeric parameters, and
docstrings (the "alpha") behind decoys before the code is sent to a cloud LLM,
while keeping a LOCAL, reversible mapping so the trader recovers the real
strategy.

This is structure-preserving SEMANTIC obfuscation --- NOT encryption and NOT
homomorphic. The cloud sees valid, debuggable structure but not the real
factors/thresholds; confidentiality is empirical. Pure standard library.
(Comments are dropped by ast.unparse; docstrings are placeholdered here.)

Levels:
  L1: rename sensitive identifiers + strip docstrings.
  L2: L1 + replace sensitive numeric parameters with decoys.
  L3: L2 + rename ALL non-builtin identifiers (more privacy, less readability).
"""
import ast

# substrings that flag an identifier as alpha-sensitive (indicators / params)
SENSITIVE_HINTS = (
    "rsi", "macd", "ema", "sma", "momentum", "threshold", "thresh",
    "window", "lookback", "weight", "alpha", "signal", "factor",
    "size", "qty", "zscore", "vol", "entry", "exit", "ratio",
)

_DOC_NODES = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _is_sensitive_name(name, extra):
    if name in extra:
        return True
    low = name.lower()
    return any(h in low for h in SENSITIVE_HINTS)


def _decoy_name(i):
    return "v_%04d" % i


def _make_numeric_decoy(orig, used):
    """A type-preserving decoy distinct from every other numeric literal."""
    base = 1001
    k = 0
    while True:
        cand = (base + k) if isinstance(orig, int) else float(base + k) + 0.5
        if cand not in used and cand != orig:
            used.add(cand)
            return cand
        k += 1


def _placeholder_docstrings(tree):
    """Replace each docstring with a neutral placeholder; return decoy->orig."""
    doc_map = {}
    for i, node in enumerate(n for n in ast.walk(tree) if isinstance(n, _DOC_NODES)):
        body = getattr(node, "body", None)
        if not body:
            continue
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
                and isinstance(first.value.value, str):
            placeholder = "DOCSTRING_%04d" % i
            doc_map[placeholder] = first.value.value
            first.value = ast.copy_location(ast.Constant(value=placeholder), first.value)
    return doc_map


class _Renamer(ast.NodeTransformer):
    def __init__(self, name_map, num_map):
        self.name_map = name_map
        self.num_map = num_map

    def visit_Name(self, node):
        if node.id in self.name_map:
            node.id = self.name_map[node.id]
        return node

    def visit_arg(self, node):
        if node.arg in self.name_map:
            node.arg = self.name_map[node.arg]
        return node

    def visit_Constant(self, node):
        v = node.value
        if isinstance(v, bool):
            return node
        if isinstance(v, (int, float)) and v in self.num_map:
            return ast.copy_location(ast.Constant(value=self.num_map[v]), node)
        return node


def obfuscate(src, level=2, sensitive_names=None):
    """Return (obfuscated_source, mapping). mapping reverses the transform."""
    extra = set(sensitive_names or [])
    tree = ast.parse(src)

    doc_map = _placeholder_docstrings(tree)

    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if level >= 3 or _is_sensitive_name(node.id, extra):
                names.add(node.id)
        elif isinstance(node, ast.arg):
            if level >= 3 or _is_sensitive_name(node.arg, extra):
                names.add(node.arg)
    name_map = {orig: _decoy_name(i) for i, orig in enumerate(sorted(names))}

    num_map = {}
    if level >= 2:
        used = {n.value for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and not isinstance(n.value, bool)
                and isinstance(n.value, (int, float))}
        originals = sorted(used, key=lambda x: (str(type(x)), x))
        for orig in originals:
            num_map[orig] = _make_numeric_decoy(orig, used)

    new_tree = _Renamer(name_map, num_map).visit(tree)
    ast.fix_missing_locations(new_tree)
    obf_src = ast.unparse(new_tree)

    mapping = {
        "names": {decoy: orig for orig, decoy in name_map.items()},   # decoy->orig
        "nums": [{"decoy": d, "orig": o} for o, d in num_map.items()],
        "docs": doc_map,                                              # placeholder->orig
        "level": level,
    }
    return obf_src, mapping


class _Restorer(ast.NodeTransformer):
    def __init__(self, name_rev, num_rev, doc_rev):
        self.name_rev = name_rev
        self.num_rev = num_rev
        self.doc_rev = doc_rev

    def visit_Name(self, node):
        if node.id in self.name_rev:
            node.id = self.name_rev[node.id]
        return node

    def visit_arg(self, node):
        if node.arg in self.name_rev:
            node.arg = self.name_rev[node.arg]
        return node

    def visit_Constant(self, node):
        v = node.value
        if isinstance(v, bool):
            return node
        if isinstance(v, (int, float)) and v in self.num_rev:
            return ast.copy_location(ast.Constant(value=self.num_rev[v]), node)
        if isinstance(v, str) and v in self.doc_rev:
            return ast.copy_location(ast.Constant(value=self.doc_rev[v]), node)
        return node


def deobfuscate(obf_src, mapping):
    """Invert obfuscate(): recover the real source from the local mapping."""
    name_rev = dict(mapping.get("names", {}))
    num_rev = {e["decoy"]: e["orig"] for e in mapping.get("nums", [])}
    doc_rev = dict(mapping.get("docs", {}))
    tree = ast.parse(obf_src)
    new_tree = _Restorer(name_rev, num_rev, doc_rev).visit(tree)
    ast.fix_missing_locations(new_tree)
    return ast.unparse(new_tree)


def leaked_literals(obf_src, secrets):
    """Structural recovery-attack check: which secrets survive in the AST?

    Numbers must match a numeric literal exactly (no '5' in '1005'); names must
    appear as an identifier; strings must appear inside a surviving string.
    """
    tree = ast.parse(obf_src)
    nums, names, strings = set(), set(), []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant):
            if isinstance(n.value, bool):
                continue
            if isinstance(n.value, (int, float)):
                nums.add(n.value)
            elif isinstance(n.value, str):
                strings.append(n.value)
        elif isinstance(n, ast.Name):
            names.add(n.id)
        elif isinstance(n, ast.arg):
            names.add(n.arg)
    leaks = []
    for s in secrets:
        if isinstance(s, bool):
            continue
        if isinstance(s, (int, float)) and s in nums:
            leaks.append(s)
        elif isinstance(s, str) and (s in names or any(s in t for t in strings)):
            leaks.append(s)
    return leaks
