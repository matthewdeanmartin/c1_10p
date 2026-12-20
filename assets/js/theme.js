// Runs before the page draws, so saved choices don't flash the default first.
try {
  const saved = localStorage.getItem("theme");
  if (saved === "dark" || saved === "light") document.documentElement.dataset.theme = saved;
  if (localStorage.getItem("text") === "large") document.documentElement.dataset.text = "large";
} catch {
  // Storage is blocked. The page uses the system's theme and normal text.
}
