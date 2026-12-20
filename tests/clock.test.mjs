import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { ageInDays, birthdayOn, isNight, moonOn } from "../assets/js/clock.js";

const BORN = "2026-12-19";

test("main phases match the U.S. Naval Observatory's table for early 2027", () => {
  // Universal Time, from https://aa.usno.navy.mil/api/moon/phases/year?year=2027
  const table = {
    "New moon": ["2027-01-07T20:24Z", "2027-02-06T15:56Z", "2027-03-08T09:29Z"],
    "First quarter": ["2027-01-15T20:34Z", "2027-02-14T07:58Z", "2027-03-15T16:25Z"],
    "Full moon": ["2027-01-22T12:17Z", "2027-02-20T23:23Z", "2027-03-22T10:44Z"],
    "Last quarter": ["2027-01-29T10:55Z", "2027-02-28T05:16Z", "2027-03-30T00:54Z"],
  };
  for (const [name, times] of Object.entries(table)) {
    for (const time of times) assert.equal(moonOn(new Date(time)).name, name, time);
  }
});

test("the days between have the phases between", () => {
  const on = (day) => moonOn(new Date(2027, 0, day, 12));
  assert.deepEqual([11, 18, 25].map((day) => on(day).name), ["Waxing crescent", "Waxing gibbous", "Waning gibbous"]);
  assert.ok(on(7).lit <= 1 && on(22).lit >= 99);
});

test("the birthday is December 19 only, on the visitor's calendar", () => {
  for (const year of [2026, 2027, 2028]) {
    const on = (day, hour) => Boolean(birthdayOn(BORN, new Date(year, 11, day, hour)));
    assert.deepEqual([on(18, 23), on(19, 0), on(19, 23), on(20, 0)], [false, true, true, false]);
  }
});

test("age, birthday and night shift", () => {
  assert.equal(ageInDays(BORN, new Date(2026, 11, 19, 23, 59)), 0);
  assert.equal(ageInDays(BORN, new Date(2026, 11, 20, 0, 1)), 1);
  assert.equal(ageInDays(BORN, new Date(2027, 11, 19)), 365);
  assert.match(birthdayOn(BORN, new Date(2028, 11, 19)).greeting, /2 today/);
  assert.equal(birthdayOn(BORN, new Date(2027, 11, 20)), undefined);
  assert.equal(birthdayOn(BORN, new Date(2025, 11, 19)), undefined);
  assert.ok(existsSync(new URL("../static/hats/cake.svg", import.meta.url)));
  assert.deepEqual([0, 5, 6, 23].map((hour) => isNight(new Date(2027, 0, 1, hour))), [true, true, false, false]);
});
