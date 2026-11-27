# Calculator

A Flask web calculator with a safe, `eval`-free expression engine.

![CI](https://github.com/sirtazaalinaqvi1214/calculator-app/actions/workflows/ci.yml/badge.svg)

## Features

- Python backend: expressions parsed with `ast`, whitelisted operators only
- Supports `+ - * / // % ^`, parentheses, `sqrt sin cos tan log ln abs`, `pi`, `e`
- Input limits: max length, max exponent, recursion and overflow handling
- Responsive frontend with keyboard support and calculation history
- JSON API and pytest suite, with GitHub Actions CI

## Run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python app.py
```

Open http://127.0.0.1:5000

## Test

```bash
pytest
```

## API

`POST /api/calculate`

```json
{ "expression": "2*(3+4)" }
```

Success: `{ "result": "14" }`. Error: `400 { "error": "Cannot divide by zero." }`

## Keyboard

Digits and `+ - * / ( ) . ^ %` type, `Enter` calculates, `Backspace` deletes, `Esc` clears.

## Structure

```
app.py            Flask app and API route
calculator.py     Safe expression evaluator
templates/        HTML
static/           CSS and JavaScript
tests/            pytest suite
```

## License

MIT
