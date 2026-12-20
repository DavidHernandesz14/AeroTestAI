import ast

from config import MAX_SOURCE_SIZE


class SourceCodeAnalyzer(ast.NodeVisitor):

    def __init__(self):
        self.functions = []
        self.classes = []
        self.imports = set()

        self.conditionals = 0
        self.loops = 0
        self.exception_handlers = 0

        self.class_stack = []
        self.scope_stack = []

    def visit_Import(self, node):

        for alias in node.names:
            self.imports.add(alias.name)

        self.generic_visit(node)

    def visit_ImportFrom(self, node):

        if node.module:
            self.imports.add(node.module)

        self.generic_visit(node)

    def visit_ClassDef(self, node):

        self.classes.append({
            "name": node.name,
            "line": node.lineno,
            "methods": [
                item.name
                for item in node.body
                if isinstance(
                    item,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                )
            ]
        })

        self.class_stack.append(node.name)
        self.scope_stack.append(("class", node.name))

        self.generic_visit(node)

        self.scope_stack.pop()
        self.class_stack.pop()

    def visit_FunctionDef(self, node):

        parameters = [
            arg.arg
            for arg in (
                node.args.posonlyargs
                + node.args.args
                + node.args.kwonlyargs
            )
        ]

        if node.args.vararg:
            parameters.append(
                "*" + node.args.vararg.arg
            )

        if node.args.kwarg:
            parameters.append(
                "**" + node.args.kwarg.arg
            )

        return_type = None

        if node.returns is not None:
            return_type = ast.unparse(node.returns)

        is_method = (
            bool(self.scope_stack)
            and self.scope_stack[-1][0] == "class"
        )

        self.functions.append({
            "name": node.name,

            "qualified_name": ".".join(
                [name for _, name in self.scope_stack]
                + [node.name]
            ),

            "type": "Method" if is_method else "Function",

            "class": (
                self.class_stack[-1]
                if is_method else None
            ),

            "parameters": parameters,

            "return_type": return_type,

            "line": node.lineno,

            "end_line": node.end_lineno,

            "docstring": ast.get_docstring(node),

            "complexity": calculate_complexity(node)
        })

        self.scope_stack.append(("function", node.name))

        self.generic_visit(node)

        self.scope_stack.pop()

    def visit_AsyncFunctionDef(self, node):

        self.visit_FunctionDef(node)

    def visit_If(self, node):

        self.conditionals += 1
        self.generic_visit(node)

    def visit_For(self, node):

        self.loops += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node):

        self.loops += 1
        self.generic_visit(node)

    def visit_While(self, node):

        self.loops += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):

        self.exception_handlers += 1
        self.generic_visit(node)


def calculate_complexity(node):
    """Estimate cyclomatic complexity of a function."""

    complexity = 1

    def count_decisions(current):

        # Exclude separately defined functions and classes.
        if isinstance(
            current,
            (ast.FunctionDef, ast.AsyncFunctionDef,
             ast.ClassDef, ast.Lambda)
        ):
            return 0

        count = 0

        if isinstance(
            current,
            (ast.If, ast.For, ast.AsyncFor,
             ast.While, ast.ExceptHandler, ast.IfExp)
        ):
            count += 1

        elif isinstance(current, ast.BoolOp):

            count += len(current.values) - 1

        for child in ast.iter_child_nodes(current):

            count += count_decisions(child)

        return count

    for statement in node.body:

        complexity += count_decisions(statement)

    return complexity


def analyze_source(source):
    """Analyze Python source code without executing it."""

    if not isinstance(source, str):

        raise ValueError("Source code must be a string.")

    if not source.strip():

        raise ValueError("Source code cannot be empty.")

    if len(source.encode("utf-8")) > MAX_SOURCE_SIZE:

        raise ValueError("Source code exceeds maximum size.")

    try:

        tree = ast.parse(source)

    except SyntaxError as error:

        raise ValueError(
            f"Syntax error on line {error.lineno}: "
            f"{error.msg}"
        ) from error

    analyzer = SourceCodeAnalyzer()

    analyzer.visit(tree)

    total_complexity = sum(
        function["complexity"]
        for function in analyzer.functions
    )

    return {
        "total_lines": len(source.splitlines()),

        "total_functions": len(analyzer.functions),

        "total_classes": len(analyzer.classes),

        "total_imports": len(analyzer.imports),

        "total_conditionals": analyzer.conditionals,

        "total_loops": analyzer.loops,

        "total_exception_handlers":
            analyzer.exception_handlers,

        "total_complexity": total_complexity,

        "imports": sorted(analyzer.imports),

        "functions": analyzer.functions,

        "classes": analyzer.classes
    }