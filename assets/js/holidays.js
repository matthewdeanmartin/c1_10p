// US federal holidays, worked out in the visitor's browser so the site needs no daily rebuild.

/** The nth weekday (0 = Sunday) of a month, or the last one when n is -1. */
function nth(year, month, weekday, n) {
  if (n === -1) {
    const last = new Date(year, month + 1, 0);
    return new Date(year, month, last.getDate() - ((last.getDay() - weekday + 7) % 7));
  }
  const first = new Date(year, month, 1);
  return new Date(year, month, 1 + ((weekday - first.getDay() + 7) % 7) + (n - 1) * 7);
}

const HOLIDAYS = [
  { hat: "party", greeting: "Happy New Year!", on: (y) => new Date(y, 0, 1) },
  { hat: "scholar", greeting: "It's Martin Luther King Jr. Day.", on: (y) => nth(y, 0, 1, 3) },
  { hat: "tricorn", greeting: "Happy Washington's Birthday!", on: (y) => nth(y, 1, 1, 3) },
  { hat: "poppy", greeting: "It's Memorial Day.", on: (y) => nth(y, 4, 1, -1) },
  { hat: "star", greeting: "Happy Juneteenth!", on: (y) => new Date(y, 5, 19) },
  { hat: "stripes", greeting: "Happy Independence Day!", on: (y) => new Date(y, 6, 4) },
  { hat: "hardhat", greeting: "Happy Labor Day!", on: (y) => nth(y, 8, 1, 1) },
  { hat: "leaf", greeting: "It's Columbus Day.", on: (y) => nth(y, 9, 1, 2) },
  { hat: "poppy", greeting: "It's Veterans Day.", on: (y) => new Date(y, 10, 11) },
  { hat: "chef", greeting: "Happy Thanksgiving!", on: (y) => nth(y, 10, 4, 4) },
  { hat: "santa", greeting: "Merry Christmas!", on: (y) => new Date(y, 11, 25) },
];

/** When a fixed date lands on a weekend, the nearest weekday is a holiday too. */
function observed(date) {
  const shift = { 6: -1, 0: 1 }[date.getDay()] ?? 0;
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + shift);
}

export function holidayOn(day) {
  const key = day.toDateString();
  const years = [day.getFullYear(), day.getFullYear() + 1]; // January 1 can be observed on December 31
  return HOLIDAYS.find(({ on }) =>
    years.some((y) => on(y).toDateString() === key || observed(on(y)).toDateString() === key),
  );
}
