import math
import numpy as np
from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result, error = None, None
    if request.method == "POST":
        try:
            r = float(request.form["r"])  # ohms
            c = float(request.form["c"]) * 1e-6  # microfarads to farads
            if r <= 0 or c <= 0:
                raise ValueError
            fc = 1 / (2 * math.pi * r * c)
            f = np.logspace(math.log10(fc) - 3, math.log10(fc) + 3, 200)
            h = 1 / (1 + 1j * 2 * np.pi * f * r * c)
            result = {
                "fc": round(fc, 2),
                "f": f.tolist(),
                "mag": (20 * np.log10(np.abs(h))).tolist(),
                "phase": np.degrees(np.angle(h)).tolist(),
            }
        except ValueError:
            error = "Please enter positive numbers for R and C."
    return render_template("index.html", result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)