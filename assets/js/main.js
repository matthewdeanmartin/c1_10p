import { createEliza } from "./eliza.js";
import { holidayOn } from "./holidays.js";

const root = document.documentElement;
const base = document.currentScript.dataset.base;

function setUpThemeButton() {
  const button = document.getElementById("theme");
  const system = matchMedia("(prefers-color-scheme: dark)");
  const isDark = () => (root.dataset.theme ? root.dataset.theme === "dark" : system.matches);
  const label = () => (button.textContent = isDark() ? "Light mode" : "Dark mode");
  button.addEventListener("click", () => {
    root.dataset.theme = isDark() ? "light" : "dark";
    try {
      localStorage.setItem("theme", root.dataset.theme);
    } catch {
      // Storage is blocked. The choice lasts until the next page.
    }
    label();
  });
  system.addEventListener("change", label);
  label();
  button.hidden = false;
}

/** Today, or the day in ?day=2026-12-25 for anyone who wants to see the hats early. */
function today() {
  const asked = /^(\d{4})-(\d\d)-(\d\d)$/.exec(new URLSearchParams(location.search).get("day") ?? "");
  return asked ? new Date(asked[1], asked[2] - 1, asked[3]) : new Date();
}

function celebrate(holiday) {
  for (const robot of document.querySelectorAll(".robot")) {
    const hat = document.createElement("img");
    hat.src = `${base}hats/${holiday.hat}.svg`;
    hat.alt = "";
    robot.append(hat);
  }
  const greeting = document.getElementById("holiday");
  if (greeting) {
    greeting.textContent = holiday.greeting;
    greeting.hidden = false;
  }
}

function setUpConsole(holiday) {
  window.eliza = createEliza();
  console.log(`%c${holiday ? `${holiday.greeting} ` : ""}ELIZA is in.`, "font: bold 1.4em Georgia, serif");
  console.log('Talk to her like this:  eliza("I need a vacation")\nShe runs in your browser. Nothing you type is sent anywhere.');
  if (!holiday) console.log("Come back on a US federal holiday. The robot dresses up.");
}

function setUpElizaPage() {
  const form = document.getElementById("eliza-form");
  if (!form) return;
  const reply = createEliza();
  const log = document.getElementById("eliza-log");
  const input = document.getElementById("said");
  const say = (who, text) => {
    const line = document.createElement("p");
    const name = document.createElement("b");
    name.textContent = `${who}: `;
    line.append(name, text);
    log.append(line);
    log.scrollTop = log.scrollHeight;
  };
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    say("You", text);
    say("ELIZA", reply(text));
    input.value = "";
  });
  say("ELIZA", "How do you do. Please tell me your problem.");
  form.hidden = false;
}

const holiday = holidayOn(today());
setUpThemeButton();
if (holiday) celebrate(holiday);
setUpConsole(holiday);
setUpElizaPage();
