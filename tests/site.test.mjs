import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { createEliza } from "../assets/js/eliza.js";
import { holidayOn } from "../assets/js/holidays.js";

test("every federal holiday in 2026, and the observed Fourth", () => {
  const expected = {
    "1/1": /New Year/, "1/19": /King/, "2/16": /Washington/, "5/25": /Memorial/, "6/19": /Juneteenth/,
    "7/3": /Independence/, "7/4": /Independence/, "9/7": /Labor/, "10/12": /Columbus/, "11/11": /Veterans/,
    "11/26": /Thanksgiving/, "12/25": /Christmas/,
  };
  const found = {};
  for (const day = new Date(2026, 0, 1); day.getFullYear() === 2026; day.setDate(day.getDate() + 1)) {
    const holiday = holidayOn(day);
    if (!holiday) continue;
    found[`${day.getMonth() + 1}/${day.getDate()}`] = holiday.greeting;
    assert.ok(existsSync(new URL(`../static/hats/${holiday.hat}.svg`, import.meta.url)), holiday.hat);
  }
  assert.deepEqual(Object.keys(found), Object.keys(expected));
  for (const [day, pattern] of Object.entries(expected)) assert.match(found[day], pattern);
});

test("weekend holidays move", () => {
  assert.match(holidayOn(new Date(2021, 11, 31)).greeting, /New Year/); // January 1, 2022 was a Saturday
  assert.match(holidayOn(new Date(2022, 11, 26)).greeting, /Christmas/); // December 25, 2022 was a Sunday
  assert.equal(holidayOn(new Date(2026, 11, 20)), undefined);
});

test("ELIZA turns words around and takes turns", () => {
  const eliza = createEliza();
  assert.equal(eliza("I need my hat."), "Why do you need your hat?");
  assert.equal(eliza("I need a break"), "Would it really help you to get a break?");
  assert.equal(eliza("I need $& constructor"), "Why do you need $& constructor?");
  assert.equal(eliza("I\u2019m tired"), "How long have you been tired?");
  assert.notEqual(eliza("blah"), eliza("blah"));
});

test("ELIZA copes with odd input and points people in crisis to help", () => {
  const eliza = createEliza();
  for (const odd of [undefined, null, "", "   ", 42, "x".repeat(9999)]) assert.ok(eliza(odd).length > 0);
  assert.match(eliza("I want to die"), /988/);
});
