"""Rule-based bug detector built on Python's ast module."""
import ast
import re
from dataclasses import dataclass, asdict

ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


@dataclass
class Issue:
    line: int
    rule: str
    severity: str
    message: str
    suggestion: str

    def to_dict(self):
        return asdict(self)


class Detector(ast.NodeVisitor):
    def __init__(self):
        self.issues = []

    def add(self, node, rule, severity, message, suggestion):
        self.issues.append(Issue(node.lineno, rule, severity, message, suggestion))

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.add(node, "bare-except", "Medium",
                     "Bare except also catches Ctrl+C and system exit.",
                     "Catch a specific exception, or at least Exception.")
        self.generic_visit(node)

    def visit_Compare(self, node):
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(right, ast.Constant) and right.value is None:
                self.add(node, "none-compare", "Low", "None is compared with == or !=.",
                         "Use 'is None' or 'is not None'.")
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        for d in node.args.defaults + node.args.kw_defaults:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                self.add(d, "mutable-default", "High",
                         "Mutable default is shared between function calls.",
                         "Default to None and create the object inside the function.")
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if name in ("eval", "exec"):
            self.add(node, "eval-exec", "Critical", f"{name}() can run arbitrary code.",
                     "Use ast.literal_eval() or explicit parsing.")
        if name == "yaml.load" and len(node.args) < 2 and not any(k.arg == "Loader" for k in node.keywords):
            self.add(node, "unsafe-yaml", "High", "yaml.load without a safe Loader.",
                     "Use yaml.safe_load().")
        for k in node.keywords:
            if k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True:
                self.add(node, "shell-true", "High", "shell=True allows command injection.",
                         "Pass a list of arguments and remove shell=True.")
        self.generic_visit(node)

    def visit_BinOp(self, node):
        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and \
                isinstance(node.right, ast.Constant) and node.right.value == 0:
            self.add(node, "zero-division", "Critical", "Division by zero.",
                     "Check the divisor before dividing.")
        self.generic_visit(node)

    def visit_Assign(self, node):
        for t in node.targets:
            if isinstance(t, ast.Name) and re.search(r"password|secret|api_key|token", t.id, re.I) \
                    and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) \
                    and node.value.value:
                self.add(node, "hardcoded-secret", "High", f"Secret stored in '{t.id}'.",
                         "Read it from an environment variable.")
        self.generic_visit(node)


def analyze(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [Issue(e.lineno or 1, "syntax-error", "Critical", e.msg,
                      "Fix the syntax first; other checks need valid code.")]
    detector = Detector()
    detector.visit(tree)
    return sorted(detector.issues, key=lambda i: (ORDER[i.severity], i.line))


FIXES = {
    "bare-except": [(r"except\s*:", "except Exception:")],
    "none-compare": [(r"!=\s*None\b", "is not None"), (r"==\s*None\b", "is None")],
    "unsafe-yaml": [(r"yaml\.load\(", "yaml.safe_load(")],
}


def auto_fix(code):
    """Apply only the small, predictable fixes. Returns new code."""
    lines = code.split("\n")
    for issue in analyze(code):
        for pattern, new in FIXES.get(issue.rule, []):
            lines[issue.line - 1] = re.sub(pattern, new, lines[issue.line - 1])
    fixed = "\n".join(lines)
    try:
        ast.parse(fixed)
    except SyntaxError:
        return code
    return fixed
