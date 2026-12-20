import { ageInDays, birthdayOn, isNight, moonOn } from "./clock.js";
import { setUpCopyButtons } from "./copy.js";
import { createEliza } from "./eliza.js";
import { holidayOn } from "./holidays.js";

const root = document.documentElement;
const { base, birthday } = document.currentScript.dataset;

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

function setUpTextButton() {
  const button = document.getElementById("text-size");
  const show = () => button.setAttribute("aria-pressed", root.dataset.text === "large");
  button.addEventListener("click", () => {
    if (root.dataset.text === "large") delete root.dataset.text;
    else root.dataset.text = "large";
    try {
      localStorage.setItem("text", root.dataset.text ?? "normal");
    } catch {
      // Storage is blocked. The choice lasts until the next page.
    }
    show();
  });
  show();
  button.hidden = false;
}

/** The visitor's time, or what ?day=2026-12-25 and ?hour=2 ask for, to see the surprises early. */
function currentTime() {
  const query = new URLSearchParams(location.search);
  const day = /^(\d{4})-(\d\d)-(\d\d)$/.exec(query.get("day") ?? "");
  const time = day ? new Date(day[1], day[2] - 1, day[3], 12) : new Date();
  if (/^(?:[01]?\d|2[0-3])$/.test(query.get("hour") ?? "")) time.setHours(query.get("hour"), 0, 0, 0);
  return time;
}

/** Lays a picture over every robot. They all share the robot's grid. */
function dressRobots(picture) {
  for (const robot of document.querySelectorAll(".robot")) {
    const layer = document.createElement("img");
    layer.src = base + picture;
    layer.alt = "";
    robot.append(layer);
  }
}

function showAge(time) {
  const age = document.getElementById("age");
  const days = ageInDays(birthday, time);
  if (age && days > 0) age.textContent = ` · ${days.toLocaleString("en-US")} ${days === 1 ? "day" : "days"} old`;
}

/** Puts today's moon beside C1-10P's link to the Naval Observatory, if the page has one. */
function showMoon(time) {
  const link = document.querySelector('main a[href^="https://aa.usno.navy.mil/"]');
  if (!link) return;
  const { icon, name, lit } = moonOn(time);
  const moon = document.createElement("span");
  moon.className = "moon";
  moon.textContent = `${icon} ${name}, ${lit}% lit`;
  link.after(" ", moon);
}

function celebrate(holiday) {
  dressRobots(`hats/${holiday.hat}.svg`);
  const greeting = document.getElementById("holiday");
  if (greeting) {
    greeting.textContent = holiday.greeting;
    greeting.hidden = false;
  }
}

/** On his birthday the banner says what his first message said. */
function sayHi() {
  const banner = document.querySelector(".marquee p");
  if (banner) banner.textContent = "HI!";
  const article = document.querySelector(".home article");
  if (!article) return;
  const born = document.querySelector(".dt-bday").textContent;
  const note = document.createElement("p");
  note.id = "birthday";
  note.className = "credit";
  note.textContent = `It's C1-10P's birthday. His first Mastodon message, on ${born}, said “Hi!”, so today the banner does too.`;
  article.prepend(note);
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

/** Labels for controls that need JavaScript. In the HTML, bots would read them as part of the page. */
function labelControls() {
  for (const control of document.querySelectorAll("[data-label]")) control.textContent = control.dataset.label;
}

const time = currentTime();
const isBirthday = birthdayOn(birthday, time);
const holiday = isBirthday ?? holidayOn(time);
labelControls();
setUpThemeButton();
setUpTextButton();
setUpCopyButtons();
if (isBirthday) sayHi();
showAge(time);
showMoon(time);
if (isNight(time)) dressRobots("night-eyes.svg");
if (holiday) celebrate(holiday);
setUpConsole(holiday);
setUpElizaPage();
