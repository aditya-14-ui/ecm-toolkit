import math
import numpy as np
from flask import Flask, render_template, request

from logic import truth_table, ExpressionError
from resistor import solve_network, ResistorError
from kmap import solve_kmap, build_grid, KMapError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024   # reject request bodies over 16 KB

R_MIN, R_MAX = 1e-3, 1e12      # ohms
C_MIN, C_MAX = 1e-6, 1e6       # microfarads
FILTER_ERROR = ("Please enter positive numbers in range: R from 0.001 to 1e12 ohms "
                "and C from 0.000001 to 1e6 microfarads.")


@app.route("/", methods=["GET", "POST"])
def index():
    result, error = None, None
    if request.method == "POST":
        try:
            r = float(request.form["r"])              # ohms
            c_micro = float(request.form["c"])        # microfarads
            ftype = request.form.get("ftype", "lowpass")
            in_range = (math.isfinite(r) and math.isfinite(c_micro)
                        and R_MIN <= r <= R_MAX and C_MIN <= c_micro <= C_MAX)
            if not in_range or ftype not in ("lowpass", "highpass"):
                raise ValueError
            c = c_micro * 1e-6
            fc = 1 / (2 * math.pi * r * c)
            f = np.logspace(math.log10(fc) - 3, math.log10(fc) + 3, 200)
            jwrc = 1j * 2 * np.pi * f * r * c
            h = 1 / (1 + jwrc) if ftype == "lowpass" else jwrc / (1 + jwrc)
            result = {
                "fc": round(fc, 2),
                "ftype": ftype,
                "f": f.tolist(),
                "mag": (20 * np.log10(np.abs(h))).tolist(),
                "phase": np.degrees(np.angle(h)).tolist(),
            }
        except (ValueError, KeyError):
            error = FILTER_ERROR
    return render_template("index.html", result=result, error=error)


@app.route("/truth-table", methods=["GET", "POST"])
def truth_table_page():
    expression, table, error = "", None, None
    if request.method == "POST":
        expression = request.form.get("expression", "")
        try:
            table = truth_table(expression)
        except ExpressionError as e:
            error = str(e)
    return render_template("truth_table.html", expression=expression, table=table, error=error)


@app.route("/resistor", methods=["GET", "POST"])
def resistor_page():
    expression, result, error = "", None, None
    if request.method == "POST":
        expression = request.form.get("expression", "")
        try:
            result = solve_network(expression)
        except ResistorError as e:
            error = str(e)
    return render_template("resistor.html", expression=expression, result=result, error=error)


@app.route("/kmap", methods=["GET", "POST"])
def kmap_page():
    form = {"n": "4", "minterms": "", "dontcares": ""}
    result, grid, error = None, None, None
    if request.method == "POST":
        form = {
            "n": request.form.get("n", "4"),
            "minterms": request.form.get("minterms", ""),
            "dontcares": request.form.get("dontcares", ""),
        }
        try:
            result = solve_kmap(form["n"], form["minterms"], form["dontcares"])
            grid = build_grid(result)
        except KMapError as e:
            error = str(e)
    return render_template("kmap.html", form=form, result=result, grid=grid, error=error)


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)