const form = document.getElementById("form");
const errorBox = document.getElementById("error");
const button = document.getElementById("submit");
const resultBox = document.getElementById("result");

const LIMITS = {
  age: [18, 100],
  height: [120, 220],
  weight: [30, 250],
  waist: [40, 200],
  hba1c: [3, 15],
};

const BMI_RANGE = [10, 80];

const LABELS = {
  age: "Age",
  height: "Height",
  weight: "Weight",
  waist: "Waist",
  hba1c: "HbA1c",
};

const ADVICE = {
  "Low risk": [
    "Keep up your current habits.",
    "Stay active and keep a balanced diet.",
  ],
  "Moderate risk": [
    "Aim for regular daily movement, such as a 30-minute walk.",
    "Cut back on sugary drinks and snacks.",
    "Re-check your measurements in a few months.",
  ],
  "High risk": [
    "Book a visit with a doctor for a proper blood test.",
    "Reduce sugary drinks and refined carbs.",
    "Regular exercise and a smaller waist size can help a lot.",
  ],
};

function riskLevel(prob) {
  if (prob < 0.35) {
    return { label: "Low risk", color: "#16a34a", text: "#ffffff", msg: "Your measurements look reassuring." };
  }
  if (prob < 0.65) {
    return { label: "Moderate risk", color: "#f59e0b", text: "#1e293b", msg: "Some of your measurements are worth watching." };
  }
  return { label: "High risk", color: "#dc2626", text: "#ffffff", msg: "Your measurements suggest a higher chance of insulin resistance." };
}

function factorText(name, bmi) {
  const texts = {
    BMI: `Your BMI (${bmi.toFixed(1)}) raised your estimated risk.`,
    Waist: "Your waist circumference raised your estimated risk. Belly fat matters most.",
    HbA1c: "Your HbA1c level raised your estimated risk.",
    Age: "Your age raised your estimated risk.",
    Female: "Your sex slightly raised your estimated risk.",
  };
  return texts[name];
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function chips(title, items, className) {
  const block = el("div", className);
  block.appendChild(el("h4", null, title));
  items.forEach((t) => block.appendChild(el("div", "chip", t)));
  return block;
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function readForm() {
  const values = {};
  for (const key of Object.keys(LIMITS)) {
    const raw = document.getElementById(key).value;
    const num = parseFloat(raw);
    if (raw === "" || Number.isNaN(num)) {
      return { error: `Please enter a number for ${LABELS[key]}.` };
    }
    const [low, high] = LIMITS[key];
    if (num < low || num > high) {
      return { error: `${LABELS[key]} must be between ${low} and ${high}.` };
    }
    values[key] = num;
  }
  const bmi = values.weight / Math.pow(values.height / 100, 2);
  if (bmi < BMI_RANGE[0] || bmi > BMI_RANGE[1]) {
    return { error: "Height and weight do not look consistent. Please check them." };
  }
  values.sex = document.getElementById("sex").value;
  return { values };
}

function render(data) {
  const { label, color, text, msg } = riskLevel(data.probability);
  const percent = Math.round(data.probability * 100);

  const strong = Object.entries(data.contributions)
    .filter(([, c]) => c > 0.1)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 2)
    .map(([name]) => "▲ " + factorText(name, data.bmi));
  const factors = strong.length
    ? strong
    : ["✔ None of your measurements pushed your risk up noticeably."];

  const ring = el("div", "ring");
  ring.style.background = `conic-gradient(${color} ${percent}%, var(--track) 0)`;
  const inner = el("div", "ring-inner");
  inner.appendChild(el("b", null, percent + "%"));
  inner.appendChild(el("span", null, "estimated risk"));
  ring.appendChild(inner);

  const badge = el("div", "badge", label);
  badge.style.background = color;
  badge.style.color = text;

  const note = el("div", "note");
  note.appendChild(el("b", null, "Not a diagnosis. "));
  note.appendChild(document.createTextNode(
    "This is an estimate for awareness only. If your risk is moderate or high, " +
    "talk to a doctor about a proper blood test."));

  resultBox.replaceChildren(
    ring,
    badge,
    el("p", "msg", msg),
    chips("What affected your result", factors, "block"),
    chips("What you can do", ADVICE[label].map((t) => "✔ " + t), "block"),
    note
  );
  resultBox.hidden = false;
  resultBox.scrollIntoView({ behavior: "smooth", block: "start" });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.hidden = true;

  const { values, error } = readForm();
  if (error) {
    showError(error);
    return;
  }

  button.disabled = true;
  button.textContent = "Calculating...";
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values),
    });
    const data = await response.json();
    if (!response.ok) {
      showError(data.error || "Something went wrong.");
      return;
    }
    render(data);
  } catch (e) {
    showError("Could not reach the server. Please try again.");
  } finally {
    button.disabled = false;
    button.textContent = "Check my risk →";
  }
});
