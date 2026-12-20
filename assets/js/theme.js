// Runs before the page draws, so a saved choice doesn't flash the other theme first.
try {
  const saved = localStorage.getItem("theme");
  if (saved === "dark" || saved === "light") document.documentElement.dataset.theme = saved;
} catch {
  // Storage is blocked. The page follows the system setting.
}
