// Things that depend on the visitor's clock: the moon, the night shift and C1-10P's age.

const DAY = 86_400_000;

const PHASES = [
  ["🌑", "New moon"], ["🌒", "Waxing crescent"], ["🌓", "First quarter"], ["🌔", "Waxing gibbous"],
  ["🌕", "Full moon"], ["🌖", "Waning gibbous"], ["🌗", "Last quarter"], ["🌘", "Waning crescent"],
];

const sin = (degrees) => Math.sin((degrees * Math.PI) / 180);
const turn = (degrees) => ((degrees % 360) + 360) % 360;

/** How far the moon is ahead of the sun in the sky, in degrees. 0 is new and 180 is full. */
function elongation(when) {
  const d = (when - Date.UTC(2000, 0, 1, 12)) / DAY;
  const moonAnomaly = 134.963 + 13.064993 * d;
  const sunAnomaly = 357.529 + 0.98560028 * d;
  const mean = 297.85 + 12.190749 * d;
  const moon = 218.316 + 13.176396 * d + 6.289 * sin(moonAnomaly) + 1.274 * sin(2 * mean - moonAnomaly)
    + 0.658 * sin(2 * mean) + 0.214 * sin(2 * moonAnomaly) - 0.186 * sin(sunAnomaly)
    - 0.114 * sin(2 * (93.272 + 13.22935 * d));
  const sun = 280.459 + 0.98564736 * d + 1.915 * sin(sunAnomaly) + 0.02 * sin(2 * sunAnomaly);
  return turn(moon - sun);
}

/** The moon on the visitor's calendar day. The four main phases are named only on the day they happen. */
export function moonOn(when) {
  const [y, m, d] = [when.getFullYear(), when.getMonth(), when.getDate()];
  const from = elongation(new Date(y, m, d));
  const moved = turn(elongation(new Date(y, m, d + 1)) - from);
  const quarter = [0, 1, 2, 3].find((q) => turn(q * 90 - from) < moved);
  const now = elongation(when);
  const [icon, name] = PHASES[quarter === undefined ? Math.floor(now / 90) * 2 + 1 : quarter * 2];
  return { icon, name, lit: Math.round(50 * (1 - sin(now + 90))) };
}

/** Midnight to 6 a.m., wherever the visitor is. */
export const isNight = (when) => when.getHours() < 6;

/** Whole calendar days since a birthday written as "2026-12-19". */
export function ageInDays(birthday, when) {
  return Math.round((Date.UTC(when.getFullYear(), when.getMonth(), when.getDate()) - Date.parse(birthday)) / DAY);
}

export function birthdayOn(birthday, when) {
  const [year, month, day] = birthday.split("-").map(Number);
  const years = when.getFullYear() - year;
  if (years < 0 || when.getMonth() + 1 !== month || when.getDate() !== day) return undefined;
  return { hat: "cake", greeting: years ? `Happy birthday! ${years} today.` : "Brand new today!" };
}
