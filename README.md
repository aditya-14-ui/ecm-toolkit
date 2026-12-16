# ECM Toolkit

**Four interactive tools for electronics students, with automated tests and a live demo. Version 1.0.**



**Live demo:** https://ecm-toolkit.onrender.com/

> Hosted on a free tier, so the first load after a period of inactivity can take about a minute.

A Flask web app with interactive tools for electronics students. It currently includes an RC filter designer that calculates the cutoff frequency and plots the Bode response.

![High-pass Bode plot](docs/screenshot-highpass.png)

![Low-pass Bode plot](docs/screenshot-lowpass.png)

![Truth table](docs/screenshot-truthtable.png)

![K-map simplifier](docs/screenshot-kmap.png)

## Features

- RC low-pass and high-pass filter options
- Cutoff frequency calculation
- Magnitude (dB) and phase (degrees) Bode plots on a log frequency axis
- -3 dB marker at the cutoff frequency
- Input validation with an error message
- Truth table generator for Boolean expressions (AND, OR, NOT, XOR), with a safe custom parser and input validation
- K-map simplifier (2-4 variables, with don't-cares) using the Quine-McCluskey algorithm, with a Gray-code grid and a prime implicant table

## How it works

Cutoff frequency: fc = 1 / (2 * pi * R * C)

- Low-pass: H(jw) = 1 / (1 + jwRC)
- High-pass: H(jw) = jwRC / (1 + jwRC)

The backend (Flask and NumPy) evaluates the transfer function over a range of frequencies around fc, and the frontend draws the plots with Plotly.

## Run it locally

```
git clone https://github.com/aditya-14-ui/ecm-toolkit.git
cd ecm-toolkit
python -m venv venv
source venv/Scripts/activate    # Windows Git Bash (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

## Tests

```
pip install -r requirements-dev.txt
python -m pytest
```

The suite covers the expression parsers, the resistor solver, the K-map simplifier (every 2- and 3-variable function, plus random 4-variable functions with don't-cares) and the web routes, including bad input.

## Feedback

Found a bug or have an idea for a new tool? [Open an issue](https://github.com/aditya-14-ui/ecm-toolkit/issues/new/choose).

## Tech stack

Python, Flask, NumPy, Plotly.js, Bootstrap, HTML/CSS

## Planned

- Resistor network solver
- K-map simplifier

## Author

YOUR NAME, first-year Electronics and Computer Engineering student
[GitHub](https://github.com/aditya-14-ui) | [LinkedIn](www.linkedin.com/in/aditya-rajeev-2ba905440)