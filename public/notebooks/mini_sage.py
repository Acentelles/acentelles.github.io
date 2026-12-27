"""
Lightweight pure-Python SageMath compatibility layer for running
"SuperSpartan by Hand" and "HyperNova by Hand" in-browser via Pyodide.

Implements: GF(p), PolynomialRing, Matrix, vector, Integer, EllipticCurve,
plus a safe `^` -> `**` source preprocessor matching Sage's exponentiation syntax.
"""

from __future__ import annotations
import ast
import io
import random
import tokenize


def sage_preparse(code: str) -> str:
    """Convert Sage's `^` exponentiation operator to Python `**` outside strings/comments."""
    tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    out = []
    for tok in tokens:
        if tok.type == tokenize.OP and tok.string == "^":
            out.append(tokenize.TokenInfo(tokenize.OP, "**", tok.start, tok.end, tok.line))
        else:
            out.append(tok)
    return tokenize.untokenize(out)


def Integer(x):
    if isinstance(x, FFElem):
        return int(x.val)
    if isinstance(x, MPoly):
        c = x.constant_value()
        return int(c.val) if isinstance(c, FFElem) else int(c)
    return int(x)


class FFElem:
    __slots__ = ("field", "val")

    def __init__(self, field: "FiniteField", val: int):
        self.field = field
        self.val = int(val) % field.p

    def _coerce(self, other):
        if isinstance(other, FFElem):
            if other.field.p != self.field.p:
                raise TypeError(f"Mismatched fields GF({self.field.p}) and GF({other.field.p})")
            return other
        if isinstance(other, int):
            return FFElem(self.field, other)
        return NotImplemented

    def __add__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return FFElem(self.field, self.val + o.val)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return FFElem(self.field, self.val - o.val)

    def __rsub__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return FFElem(self.field, o.val - self.val)

    def __neg__(self):
        return FFElem(self.field, -self.val)

    def __mul__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return FFElem(self.field, self.val * o.val)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        if o.val == 0:
            raise ZeroDivisionError("Division by zero in finite field")
        return FFElem(self.field, self.val * pow(o.val, -1, self.field.p))

    def __pow__(self, exp: int):
        if not isinstance(exp, int):
            exp = Integer(exp)
        if exp < 0:
            if self.val == 0:
                raise ZeroDivisionError("Inverse of zero in finite field")
            return FFElem(self.field, pow(self.val, exp, self.field.p))
        return FFElem(self.field, pow(self.val, exp, self.field.p))

    def __eq__(self, other):
        if isinstance(other, FFElem):
            return self.field.p == other.field.p and self.val == other.val
        if isinstance(other, int):
            return self.val == (other % self.field.p)
        return False

    def __hash__(self):
        return hash((self.field.p, self.val))

    def __int__(self):
        return self.val

    def __bool__(self):
        return self.val != 0

    def __repr__(self):
        return str(self.val)

    def signed(self) -> int:
        p = self.field.p
        return self.val - p if self.val > p // 2 else self.val


class FiniteField:
    def __init__(self, p: int):
        self.p = int(p)

    def __call__(self, x) -> FFElem:
        if isinstance(x, FFElem) and x.field.p == self.p:
            return x
        return FFElem(self, Integer(x))

    def random_element(self) -> FFElem:
        return FFElem(self, random.randrange(0, self.p))

    def __repr__(self):
        return f"Finite Field of size {self.p}"


def GF(p: int) -> FiniteField:
    return FiniteField(p)


class MPoly:
    """Sparse multivariate polynomial over GF(p), matching Sage's signed-repr style."""

    __slots__ = ("ring", "terms")

    def __init__(self, ring: "MPolyRing", terms: dict[tuple[int, ...], int]):
        self.ring = ring
        p = ring.field.p
        cleaned: dict[tuple[int, ...], int] = {}
        for exp, coeff in terms.items():
            c = coeff % p
            if c:
                cleaned[exp] = c
        self.terms = cleaned

    def _coerce(self, other) -> "MPoly":
        if isinstance(other, MPoly):
            if other.ring is not self.ring:
                raise TypeError("Polynomials belong to different rings")
            return other
        if isinstance(other, (int, FFElem)):
            return self.ring.constant(other)
        return NotImplemented

    def __add__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        res = dict(self.terms)
        p = self.ring.field.p
        for exp, c in o.terms.items():
            nv = (res.get(exp, 0) + c) % p
            if nv:
                res[exp] = nv
            elif exp in res:
                del res[exp]
        return MPoly(self.ring, res)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return self + (-o)

    def __rsub__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        return o - self

    def __neg__(self):
        p = self.ring.field.p
        return MPoly(self.ring, {e: (-c) % p for e, c in self.terms.items()})

    def __mul__(self, other):
        o = self._coerce(other)
        if o is NotImplemented:
            return NotImplemented
        if not self.terms or not o.terms:
            return self.ring.zero()
        res: dict[tuple[int, ...], int] = {}
        p = self.ring.field.p
        nvars = len(self.ring.names)
        for e1, c1 in self.terms.items():
            for e2, c2 in o.terms.items():
                e = tuple(e1[i] + e2[i] for i in range(nvars))
                res[e] = (res.get(e, 0) + c1 * c2) % p
        return MPoly(self.ring, res)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __pow__(self, exp: int):
        n = Integer(exp)
        if n < 0:
            raise ValueError("Negative exponent on polynomial")
        result = self.ring.one()
        base = self
        while n > 0:
            if n & 1:
                result = result * base
            base = base * base
            n >>= 1
        return result

    def __call__(self, **kwargs):
        nvars = len(self.ring.names)
        subs: dict[int, MPoly] = {}
        for name, val in kwargs.items():
            if name not in self.ring.name_to_idx:
                raise KeyError(f"Unknown variable '{name}'")
            subs[self.ring.name_to_idx[name]] = self._coerce(val)
        if not subs:
            return self
        acc = self.ring.zero()
        for exp, coeff in self.terms.items():
            rem_exp = list(exp)
            factor = self.ring.constant(coeff)
            for idx, sub_poly in subs.items():
                power = rem_exp[idx]
                if power:
                    rem_exp[idx] = 0
                    factor = factor * (sub_poly ** power)
            if factor.terms:
                mon = MPoly(self.ring, {tuple(rem_exp): 1})
                acc = acc + factor * mon
        return acc

    def degree(self, var=None) -> int:
        if not self.terms:
            return -1
        if var is None:
            return max(sum(e) for e in self.terms)
        if isinstance(var, MPoly):
            for idx, name in enumerate(self.ring.names):
                if var == self.ring.var(idx):
                    return max(e[idx] for e in self.terms)
            raise ValueError("Expected a generator variable")
        idx = self.ring.name_to_idx[str(var)]
        return max(e[idx] for e in self.terms)

    def is_constant(self) -> bool:
        if not self.terms:
            return True
        return len(self.terms) == 1 and all(e == 0 for e in next(iter(self.terms)))

    def constant_value(self) -> FFElem:
        if not self.terms:
            return self.ring.field(0)
        zero_exp = (0,) * len(self.ring.names)
        if len(self.terms) == 1 and zero_exp in self.terms:
            return self.ring.field(self.terms[zero_exp])
        raise ValueError("Polynomial is not constant")

    def __eq__(self, other):
        if isinstance(other, MPoly):
            return self.ring is other.ring and self.terms == other.terms
        if isinstance(other, (int, FFElem)):
            return self.terms == self.ring.constant(other).terms
        return False

    def __repr__(self):
        if not self.terms:
            return "0"
        p = self.ring.field.p
        names = self.ring.names
        # Degree-lexicographic ordering (matches Sage's degrevlex look)
        ordered = sorted(
            self.terms.items(),
            key=lambda kv: (sum(kv[0]), kv[0]),
            reverse=True,
        )
        parts = []
        for idx, (exp, coeff) in enumerate(ordered):
            c = coeff - p if coeff > p // 2 else coeff
            neg = c < 0
            abs_c = -c if neg else c
            mon_parts = []
            for v_i, power in enumerate(exp):
                if power == 1:
                    mon_parts.append(names[v_i])
                elif power > 1:
                    mon_parts.append(f"{names[v_i]}^{power}")
            mon_str = "*".join(mon_parts)
            if not mon_str:
                term_str = str(abs_c)
            elif abs_c == 1:
                term_str = mon_str
            else:
                term_str = f"{abs_c}*{mon_str}"
            if idx == 0:
                parts.append(f"-{term_str}" if neg else term_str)
            else:
                parts.append(f" - {term_str}" if neg else f" + {term_str}")
        return "".join(parts)


class MPolyRing:
    def __init__(self, field: FiniteField, nvars: int, names):
        self.field = field
        if isinstance(names, str):
            parsed = [s.strip() for s in names.split(",") if s.strip()]
        else:
            parsed = list(names)
        if len(parsed) != nvars:
            raise ValueError(f"Expected {nvars} variable names, got {len(parsed)}")
        self.names = tuple(parsed)
        self.name_to_idx = {name: i for i, name in enumerate(self.names)}
        self._zero_exp = (0,) * nvars

    def gens(self):
        return tuple(self.var(i) for i in range(len(self.names)))

    def var(self, idx: int) -> MPoly:
        exp = [0] * len(self.names)
        exp[idx] = 1
        return MPoly(self, {tuple(exp): 1})

    def zero(self) -> MPoly:
        return MPoly(self, {})

    def one(self) -> MPoly:
        return MPoly(self, {self._zero_exp: 1})

    def constant(self, val) -> MPoly:
        c = Integer(val) % self.field.p
        return MPoly(self, {self._zero_exp: c}) if c else self.zero()


def PolynomialRing(field: FiniteField, nvars: int, names) -> MPolyRing:
    return MPolyRing(field, nvars, names)


class Vec:
    def __init__(self, field: FiniteField | None, entries):
        self.field = field
        if field is not None:
            self.entries = [field(x) for x in entries]
        else:
            self.entries = list(entries)

    def __len__(self):
        return len(self.entries)

    def __getitem__(self, item):
        if isinstance(item, slice):
            return Vec(self.field, self.entries[item])
        return self.entries[item]

    def __iter__(self):
        return iter(self.entries)

    def __add__(self, other: "Vec"):
        if not isinstance(other, Vec) or len(self) != len(other):
            raise TypeError("Vector addition requires vectors of matching length")
        return Vec(self.field or other.field, [a + b for a, b in zip(self.entries, other.entries)])

    def __sub__(self, other: "Vec"):
        if not isinstance(other, Vec) or len(self) != len(other):
            raise TypeError("Vector subtraction requires vectors of matching length")
        return Vec(self.field or other.field, [a - b for a, b in zip(self.entries, other.entries)])

    def __mul__(self, scalar):
        return Vec(self.field, [a * scalar for a in self.entries])

    def __rmul__(self, scalar):
        return Vec(self.field, [scalar * a for a in self.entries])

    def dot_product(self, other: "Vec"):
        acc = self.field(0) if self.field else 0
        for a, b in zip(self.entries, other.entries):
            acc = acc + a * b
        return acc

    def column(self) -> "Mat":
        return Mat(self.field, [[x] for x in self.entries])

    def __eq__(self, other):
        if isinstance(other, Vec):
            return self.entries == other.entries
        return False

    def __repr__(self):
        return "(" + ", ".join(repr(x) for x in self.entries) + ")"


def vector(*args) -> Vec:
    if len(args) == 1:
        return Vec(None, args[0])
    if len(args) == 2:
        return Vec(args[0], args[1])
    raise TypeError("vector expects (entries,) or (field, entries)")


class Mat:
    def __init__(self, field: FiniteField | None, rows):
        self.field = field
        if field is not None:
            self.rows = [[field(x) for x in row] for row in rows]
        else:
            self.rows = [list(row) for row in rows]

    def nrows(self) -> int:
        return len(self.rows)

    def ncols(self) -> int:
        return len(self.rows[0]) if self.rows else 0

    def __getitem__(self, idx: int):
        return self.rows[idx]

    def __mul__(self, other):
        if isinstance(other, Mat):
            if self.ncols() != other.nrows():
                raise ValueError("Matrix dimension mismatch")
            f = self.field or other.field
            out = []
            for i in range(self.nrows()):
                row = []
                for j in range(other.ncols()):
                    acc = f(0) if f else 0
                    for k_i in range(self.ncols()):
                        acc = acc + self.rows[i][k_i] * other.rows[k_i][j]
                    row.append(acc)
                out.append(row)
            return Mat(f, out)
        return Mat(self.field, [[x * other for x in r] for r in self.rows])

    def __rmul__(self, scalar):
        return Mat(self.field, [[scalar * x for x in r] for r in self.rows])

    def __sub__(self, other: "Mat"):
        f = self.field or other.field
        return Mat(
            f,
            [[a - b for a, b in zip(r1, r2)] for r1, r2 in zip(self.rows, other.rows)],
        )

    def elementwise_product(self, other: "Mat") -> "Mat":
        f = self.field or other.field
        return Mat(
            f,
            [[a * b for a, b in zip(r1, r2)] for r1, r2 in zip(self.rows, other.rows)],
        )

    def __eq__(self, other):
        if not isinstance(other, Mat) or self.nrows() != other.nrows() or self.ncols() != other.ncols():
            return False
        for r1, r2 in zip(self.rows, other.rows):
            for a, b in zip(r1, r2):
                if a != b:
                    return False
        return True

    def __repr__(self):
        return "\n".join("[" + " ".join(repr(x) for x in r) + "]" for r in self.rows)


def Matrix(field: FiniteField, rows) -> Mat:
    return Mat(field, rows)


class ECPoint:
    __slots__ = ("curve", "x", "y", "inf")

    def __init__(self, curve: "EllipticCurveGroup", x=None, y=None, inf: bool = False):
        self.curve = curve
        self.inf = inf
        if inf:
            self.x = None
            self.y = None
        else:
            q = curve.field.p
            self.x = int(x) % q
            self.y = int(y) % q
            if (self.y * self.y - (self.x**3 + curve.a * self.x + curve.b)) % q != 0:
                raise ValueError(f"Point ({self.x}, {self.y}) is not on {curve}")

    def __add__(self, other):
        if other == 0:
            return self
        if not isinstance(other, ECPoint) or other.curve is not self.curve:
            return NotImplemented
        if self.inf:
            return other
        if other.inf:
            return self
        q = self.curve.field.p
        if self.x == other.x and (self.y + other.y) % q == 0:
            return ECPoint(self.curve, inf=True)
        if self.x == other.x and self.y == other.y:
            lam = (3 * self.x * self.x + self.curve.a) * pow(2 * self.y, -1, q) % q
        else:
            lam = (other.y - self.y) * pow(other.x - self.x, -1, q) % q
        x3 = (lam * lam - self.x - other.x) % q
        y3 = (lam * (self.x - x3) - self.y) % q
        return ECPoint(self.curve, x3, y3)

    def __radd__(self, other):
        if other == 0:
            return self
        return self.__add__(other)

    def __neg__(self):
        if self.inf:
            return self
        return ECPoint(self.curve, self.x, (-self.y) % self.curve.field.p)

    def __sub__(self, other):
        return self + (-other)

    def __rmul__(self, scalar):
        n = Integer(scalar)
        if n < 0:
            return (-n) * (-self)
        res = ECPoint(self.curve, inf=True)
        addend = self
        while n > 0:
            if n & 1:
                res = res + addend
            addend = addend + addend
            n >>= 1
        return res

    def __mul__(self, scalar):
        return self.__rmul__(scalar)

    def __eq__(self, other):
        if not isinstance(other, ECPoint) or other.curve is not self.curve:
            return False
        if self.inf and other.inf:
            return True
        return (not self.inf) and (not other.inf) and self.x == other.x and self.y == other.y

    def __repr__(self):
        if self.inf:
            return "(0 : 1 : 0)"
        return f"({self.x} : {self.y} : 1)"


class EllipticCurveGroup:
    def __init__(self, field: FiniteField, coeffs):
        self.field = field
        self.a = int(coeffs[0]) % field.p
        self.b = int(coeffs[1]) % field.p
        self._order: int | None = None

    def __call__(self, *args) -> ECPoint:
        if len(args) == 1 and args[0] == 0:
            return ECPoint(self, inf=True)
        if len(args) == 2:
            return ECPoint(self, args[0], args[1])
        raise TypeError("Call E(0) for infinity or E(x, y) for affine point")

    def order(self) -> int:
        if self._order is None:
            q = self.field.p
            cnt = 1
            for x in range(q):
                rhs = (x * x * x + self.a * x + self.b) % q
                if rhs == 0:
                    cnt += 1
                elif pow(rhs, (q - 1) // 2, q) == 1:
                    cnt += 2
            self._order = cnt
        return self._order

    def __repr__(self):
        return f"Elliptic Curve y^2 = x^3 + {self.a}*x + {self.b} over GF({self.field.p})"


def EllipticCurve(field: FiniteField, coeffs) -> EllipticCurveGroup:
    return EllipticCurveGroup(field, coeffs)


def run_sage_cell(code: str, env: dict) -> tuple[str, str]:
    """Execute one Sage cell in `env` and return (stdout_text, last_expr_repr)."""
    preparsed = sage_preparse(code)
    tree = ast.parse(preparsed, mode="exec")
    stdout_buf = io.StringIO()
    import contextlib

    last_val = None
    with contextlib.redirect_stdout(stdout_buf):
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            expr_node = ast.Expression(body=tree.body.pop().value)
            if tree.body:
                exec(compile(tree, "<cell>", "exec"), env)
            last_val = eval(compile(expr_node, "<cell>", "eval"), env)
        else:
            exec(compile(tree, "<cell>", "exec"), env)
    out_text = stdout_buf.getvalue()
    repr_text = "" if last_val is None else repr(last_val)
    return out_text, repr_text
