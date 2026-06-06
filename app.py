import ast
import operator

from flask import Flask, render_template, request

app = Flask(__name__)

MAX_EXPRESSION_LENGTH = 100
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def evaluate_expression(expression):
    """Evaluate simple arithmetic without exposing Python's eval."""
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")

    tree = ast.parse(expression, mode="eval")
    return _evaluate_node(tree.body)


def _evaluate_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        return OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
        return UNARY_OPERATORS[type(node.op)](_evaluate_node(node.operand))

    raise ValueError("Unsupported expression")


def format_result(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


@app.route("/")
def home():
    return render_template("index.html", expression="", result=None)


@app.route("/calculate", methods=["POST"])
def calculate():
    expression = request.form.get("expression", "").strip()

    if not expression:
        return render_template("index.html", expression="", result="Error")

    try:
        result = format_result(evaluate_expression(expression))
        return render_template("index.html", expression=expression, result=result)
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError):
        return render_template("index.html", expression=expression, result="Error")


if __name__ == "__main__":
    app.run(debug=True)
