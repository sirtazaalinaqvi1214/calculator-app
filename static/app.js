(() => {
  const MAX_LENGTH = 200;
  const MAX_HISTORY = 8;
  const OPERATORS = new Set(["+", "−", "×", "÷", "^"]);

  const exprEl = document.getElementById("expression");
  const resultEl = document.getElementById("result");
  const historyEl = document.getElementById("history");

  let expression = "";
  let fresh = false; // true right after "=" so the next key starts a new calculation
  let lastResult = "";
  let history = [];

  const toApi = (s) =>
    s.replaceAll("÷", "/").replaceAll("×", "*").replaceAll("−", "-").replaceAll("π", "pi");

  function render() {
    exprEl.textContent = expression || "0";
  }

  function showResult(text, isError = false) {
    resultEl.textContent = text;
    resultEl.classList.toggle("error", isError);
  }

  function append(text) {
    if (fresh) {
      expression = OPERATORS.has(text) ? lastResult : "";
      fresh = false;
      showResult("");
    }
    if (expression.length + text.length > MAX_LENGTH) return;
    expression += text;
    render();
  }

  function backspace() {
    if (fresh) { fresh = false; showResult(""); }
    expression = expression.replace(/(sqrt\(|.)$/u, "");
    render();
  }

  function clearAll() {
    expression = "";
    fresh = false;
    lastResult = "";
    showResult("");
    render();
  }

  function renderHistory() {
    historyEl.replaceChildren();
    if (!history.length) {
      const li = document.createElement("li");
      li.className = "empty";
      li.textContent = "Results you calculate appear here.";
      historyEl.append(li);
      return;
    }
    history.forEach((item) => {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = `${item.expression} = ${item.result}`;
      btn.addEventListener("click", () => {
        expression = item.expression;
        fresh = false;
        showResult("");
        render();
      });
      li.append(btn);
      historyEl.append(li);
    });
  }

  async function evaluate() {
    if (!expression) return;
    try {
      const res = await fetch("/api/calculate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ expression: toApi(expression) }),
      });
      const data = await res.json();
      if (!res.ok) {
        showResult(data.error || "Something went wrong.", true);
        return;
      }
      showResult(data.result);
      lastResult = data.result;
      fresh = true;
      history = [{ expression, result: data.result }, ...history].slice(0, MAX_HISTORY);
      renderHistory();
    } catch {
      showResult("Cannot reach the server.", true);
    }
  }

  document.getElementById("keys").addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    if (btn.dataset.insert) append(btn.dataset.insert);
    else if (btn.dataset.action === "clear") clearAll();
    else if (btn.dataset.action === "back") backspace();
    else if (btn.dataset.action === "equals") evaluate();
  });

  document.getElementById("clear-history").addEventListener("click", () => {
    history = [];
    renderHistory();
  });

  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key;
    if (/^[0-9.()+%^]$/.test(k)) append(k);
    else if (k === "-") append("−");
    else if (k === "*") append("×");
    else if (k === "/") { e.preventDefault(); append("÷"); }
    else if (k === "Enter" || k === "=") { e.preventDefault(); evaluate(); }
    else if (k === "Backspace") backspace();
    else if (k === "Escape") clearAll();
  });

  renderHistory();
  render();
})();
