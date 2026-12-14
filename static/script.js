
const form = document.getElementById("url-form");
const input = document.getElementById("url-input");
const button = document.getElementById("check-btn");
const result = document.getElementById("result");

function showResult(message, type = "") {
  result.textContent = message;
  result.className = type;
}

// Basic URL validation
function isValidUrl(text) {
  if (/\s/.test(text)) return false;

  try {
    const address = text.includes("://") ? text : "http://" + text;
    const url = new URL(address);

    return (
      ["http:", "https:"].includes(url.protocol) &&
      url.hostname.includes(".")
    );
  } catch {
    return false;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const url = input.value.trim();

  if (!url) {
    return showResult("Enter a URL to check.", "danger");
  }

  if (!isValidUrl(url)) {
    return showResult(
      "That is not a valid URL. Try something like https://example.com",
      "danger"
    );
  }

  button.disabled = true;
  showResult("Checking...");

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Prediction failed");
    }

    const probabilities = data.class_probabilities;

    if (
      !probabilities ||
      typeof probabilities.legitimate !== "number" ||
      typeof probabilities.phishing !== "number"
    ) {
      throw new Error("Invalid probability data");
    }

    const disclaimer =
      "\n\nNote: This prediction does not guarantee website safety.";

    if (data.prediction === "phishing") {
      showResult(
        `Potential phishing detected!\n` +
        `Model estimate: ${probabilities.phishing.toFixed(2)}% phishing` +
        disclaimer,
        "danger"
      );

    } else if (data.prediction === "legitimate") {
      showResult(
        `Likely legitimate\n` +
        `Model estimate: ${probabilities.legitimate.toFixed(2)}% legitimate` +
        disclaimer,
        "safe"
      );

    } else {
      throw new Error("Unexpected prediction");
    }

  } catch (error) {
    console.error("Prediction error:", error);

    showResult(
      "Could not get a prediction. Make sure the Flask server is running.",
      "danger"
    );

  } finally {
    button.disabled = false;
  }
});
