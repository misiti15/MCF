"""Splits a lab module's mask() into its AND-ed conditions without retyping them: the module's own source is loaded with every
`a & b`, `m &= x`, `m |= x`, np.asarray(m, dtype=bool) and thinning call replaced by a helper that computes the same value and also
remembers the operands. AND of the parts is compared with the untouched mask() on every row (recompute.py). Educational only."""
import ast, importlib.util, sys
import numpy as np
class T(np.ndarray):
    conj = None
    def __array_finalize__(self, o): self.conj = None      # any other operation (~, |, comparison) drops the memory
def _w(v, conj): r = np.asarray(v).view(T); r.conj = conj; return r
def _parts(x, src):
    c = getattr(x, "conj", None) if isinstance(x, T) else None
    return c if c else [(src, np.asarray(x))]
def _and(a, b, sa, sb):
    if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.dtype == bool and b.dtype == bool): return a & b
    return _w(np.asarray(a) & np.asarray(b), _parts(a, sa) + _parts(b, sb))
def _or(a, b):
    if isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.dtype == bool and not np.asarray(a).any(): return b   # m = zeros; m |= leg
    return np.asarray(a) | np.asarray(b)
def _as(x): return x if isinstance(x, T) else np.asarray(x, dtype=bool)
def _thin(out, m): return _w(out, _parts(m, "mask") + [("THIN", np.asarray(out))])
class R(ast.NodeTransformer):
    def visit_FunctionDef(self, n):
        if any("njit" in ast.unparse(d) or "jit" in ast.unparse(d) for d in n.decorator_list): return n
        o, self.fn = getattr(self, "fn", None), n.name; self.generic_visit(n); self.fn = o; return n
    def visit_If(self, n):          # an early "return zeros" shortcut on market columns: a pure speed-up, removed so the parts are still computed
        self.generic_visit(n)
        if len(n.body) == 1 and isinstance(n.body[0], ast.Return) and ".any(" in ast.unparse(n.test) or (len(n.body) == 1 and isinstance(n.body[0], ast.Return) and "np.any" in ast.unparse(n.test)): return ast.Pass()
        return n
    def visit_BinOp(self, n):
        sa, sb = ast.unparse(n.left), ast.unparse(n.right); self.generic_visit(n)
        if isinstance(n.op, ast.BitAnd): return ast.Call(ast.Name("__and", ast.Load()), [n.left, n.right, ast.Constant(sa), ast.Constant(sb)], [])
        return n
    def visit_AugAssign(self, n):
        sv = ast.unparse(n.value); self.generic_visit(n)
        if isinstance(n.target, ast.Name) and (isinstance(n.op, ast.BitAnd) or (isinstance(n.op, ast.BitOr) and getattr(self, "fn", None) == "mask")):
            l = ast.Name(n.target.id, ast.Load())
            v = ast.Call(ast.Name("__and", ast.Load()), [l, n.value, ast.Constant(n.target.id), ast.Constant(sv)], []) if isinstance(n.op, ast.BitAnd) else ast.Call(ast.Name("__or", ast.Load()), [l, n.value], [])
            return ast.Assign([ast.Name(n.target.id, ast.Store())], v)
        return n
    def visit_Call(self, n):
        self.generic_visit(n); f = ast.unparse(n.func)
        if f == "np.asarray" and len(n.args) == 1 and n.keywords and ast.unparse(n.keywords[0].value) == "bool": return ast.Call(ast.Name("__as", ast.Load()), [n.args[0]], [])
        if f in ("_thin", "L.first_hit"): return ast.Call(ast.Name("__thin", ast.Load()), [n, n.args[0]], [])
        return n
def load(path, name):
    """The module at `path`, instrumented, executed under `name` (modules read their side / leg from the name)."""
    spec = importlib.util.spec_from_file_location(name, path); mod = importlib.util.module_from_spec(spec)
    tree = ast.fix_missing_locations(R().visit(ast.parse(open(path).read())))
    mod.__dict__.update(__and=_and, __or=_or, __as=_as, __thin=_thin); exec(compile(tree, str(path), "exec"), mod.__dict__)
    if hasattr(mod, "U32"): mod.U32 = load(mod.U32.__spec__.origin, mod.U32.__name__)     # ETFDISP wraps ULT-32
    return mod
MEMBER = ("isin(SYMB", "np.isin(sym", "g['", "adv >=", "inw")          # name lists a live frame (no symbol column) never checks; the YAML `symbols` list does it
def is_member(label): return any(k in label for k in MEMBER)
def conds(mod, f):
    """(value, [(label, bool array)...]) of the instrumented mask on frame f."""
    m = mod.mask(f); c = _parts(m, "mask"); C = getattr(mod, "CONDS", None)
    if C and len(c) >= 2 + len(C) and any("<= v" in s or "== v" in s or ">= v" in s for s, _ in c):      # generated modules: name the loop's conditions
        c = c[:2] + [(f"{a} {o} {v:.4g}" if not isinstance(v, str) else f"{a} {o} {v}", x) for (a, o, v), (_, x) in zip(C, c[2:2 + len(C)])] + c[2 + len(C):]
    return np.asarray(m), [(s, np.asarray(x, bool)) for s, x in c]
