"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const orders = require("./order.js");

const TODAY = "2027-01-06"; // a Wednesday
const good = (changes = {}) => ({ quantities: { sourdough: "2", bun: "1" }, date: "2027-01-09", name: "Ada Sample", phone: "555 0100 12", ...changes });
const read = (name) => fs.readFileSync(path.join(__dirname, name), "utf8");

test("TC-01 a valid order has no errors", () => assert.deepEqual(orders.validate(good(), TODAY), {}));

test("TC-02 bad quantities are refused and named", () => {
  for (const bad of ["-1", "1.5", "21", "1e1", "abc"]) {
    assert.match(orders.validate(good({ quantities: { rye: bad } }), TODAY).rye, /Dark rye/);
  }
  assert.deepEqual(orders.validate(good({ quantities: { rye: "20" } }), TODAY), {});
});

test("TC-03 an empty order is refused", () => {
  assert.match(orders.validate(good({ quantities: {} }), TODAY).sourdough, /at least one/);
});

test("TC-04 the total is exact", () => {
  assert.equal(orders.money(orders.totalCents({ sourdough: "2", bun: "3" })), "$24.25");
  assert.equal(orders.money(orders.totalCents({})), "$0.00");
});

test("TC-05 pickup needs two full days", () => {
  assert.match(orders.validate(good({ date: "2027-01-08" }), TODAY).date, /two full days/);
  assert.match(orders.validate(good({ date: "2026-01-09" }), TODAY).date, /two full days/);
  assert.equal(orders.firstPickup(TODAY), "2027-01-09");
});

test("TC-06 Mondays and invalid dates are refused", () => {
  assert.match(orders.validate(good({ date: "2027-01-11" }), TODAY).date, /Mondays/);
  assert.equal(orders.validate(good({ date: "2027-01-12" }), TODAY).date, undefined); // Tuesday is open
  for (const bad of ["", "2027-02-30", "tomorrow"]) assert.match(orders.validate(good({ date: bad }), TODAY).date, /Choose a pickup day/);
  assert.equal(orders.firstPickup("2027-01-08"), "2027-01-12"); // Monday the 11th moves to Tuesday
  assert.equal(orders.firstPickup("2027-01-09"), "2027-01-12");
});

test("TC-07 name and phone are required", () => {
  const errors = orders.validate(good({ name: "  ", phone: "12345" }), TODAY);
  assert.ok(errors.name && errors.phone);
});

test("TC-08 the email holds the whole order", () => {
  const link = new URL(orders.mailLink(good()));
  assert.equal(link.pathname, orders.SETTINGS.email);
  const body = link.searchParams.get("body");
  for (const part of ["2 x Sourdough loaf", "1 x Cardamom bun", "$16.75", "2027-01-09", "Ada Sample"]) assert.ok(body.includes(part), part);
});

test("TC-09 a hostile name cannot change the recipient or add fields", () => {
  const link = new URL(orders.mailLink(good({ name: "A\r\nBcc: x@evil.example&cc=y@evil.example?to=z" })));
  assert.equal(link.pathname, orders.SETTINGS.email);
  assert.deepEqual([...link.searchParams.keys()], ["subject", "body"]);
  assert.ok(!/^Bcc:/m.test(link.searchParams.get("body")));
});

test("TC-43 an emoji cut at the length limit, or already broken, still gives a link", () => {
  for (const [name, kept] of [["a".repeat(99) + "\u{1F600}", "a".repeat(99)], ["Ada \uD83D", "Ada"], ["Ada \u{1F600}", "Ada \u{1F600}"]]) {
    const body = new URL(orders.mailLink(good({ name }))).searchParams.get("body");
    assert.ok(body.split("\r\n").includes(`Name: ${kept}`), body);
  }
});

test("TC-10 every field has a label and a linked error", () => {
  const html = read("index.html");
  for (const id of ["date", "name", "phone"]) {
    assert.ok(html.includes(`<label for="${id}">`) && html.includes(`aria-describedby="${id}-error"`) && html.includes(`id="${id}-error"`), id);
  }
});

test("TC-11 the page has no storage, network or outside resources", () => {
  const all = ["index.html", "page.js", "order.js", "style.css"].map(read).join("\n");
  assert.ok(!/localStorage|sessionStorage|document\.cookie|fetch\(|XMLHttpRequest|sendBeacon|https?:\/\/|innerHTML/.test(all));
});

test("TC-12 the page is under 50 KB", () => {
  const size = ["index.html", "page.js", "order.js", "style.css"].reduce((n, f) => n + fs.statSync(path.join(__dirname, f)).size, 0);
  assert.ok(size < 50 * 1024, `${size} bytes`);
});
