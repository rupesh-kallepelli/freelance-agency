// Order rules. No page access here, so these functions can be tested in Node.
(function (root) {
  "use strict";

  const SETTINGS = {
    email: "orders@crumb-bakery.example",
    noticeDays: 2,
    closedWeekday: 1, // Monday, as in Date.getUTCDay(): Sunday is 0
    maxPerItem: 20,
    menu: [
      { id: "sourdough", name: "Sourdough loaf", cents: 650 },
      { id: "rye", name: "Dark rye", cents: 700 },
      { id: "croissant", name: "Butter croissant", cents: 325 },
      { id: "bun", name: "Cardamom bun", cents: 375 },
    ],
  };

  const DAY = 24 * 60 * 60 * 1000;

  // Dates are handled as calendar days, so clock changes and time zones cannot shift them.
  function parseDay(text) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text || "");
    if (!match) return null;
    const [year, month, day] = match.slice(1).map(Number);
    const time = Date.UTC(year, month - 1, day);
    const date = new Date(time);
    return date.getUTCMonth() === month - 1 && date.getUTCDate() === day ? time : null;
  }

  function localDay(date) {
    const pad = (n) => String(n).padStart(2, "0");
    return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
  }

  // Two full days of notice: an order placed on day 1 can be collected on day 4.
  function firstPickup(today) {
    let time = parseDay(today) + (SETTINGS.noticeDays + 1) * DAY;
    if (new Date(time).getUTCDay() === SETTINGS.closedWeekday) time += DAY;
    return new Date(time).toISOString().slice(0, 10);
  }

  function quantity(value) {
    const text = String(value ?? "").trim();
    if (text === "") return 0;
    const number = /^\d+$/.test(text) ? Number(text) : NaN;
    return number <= SETTINGS.maxPerItem ? number : NaN;
  }

  function totalCents(quantities) {
    return SETTINGS.menu.reduce((sum, item) => sum + item.cents * (quantity(quantities[item.id]) || 0), 0);
  }

  function money(cents) {
    return `$${(cents / 100).toFixed(2)}`;
  }

  function validate(order, today) {
    const errors = {};
    let items = 0;
    for (const item of SETTINGS.menu) {
      const count = quantity(order.quantities[item.id]);
      if (Number.isNaN(count)) errors[item.id] = `${item.name}: enter a whole number from 0 to ${SETTINGS.maxPerItem}.`;
      else items += count;
    }
    if (items === 0 && Object.keys(errors).length === 0) errors[SETTINGS.menu[0].id] = "Choose at least one item.";

    const day = parseDay(order.date);
    if (day === null) errors.date = "Choose a pickup day.";
    else if (day < parseDay(today) + (SETTINGS.noticeDays + 1) * DAY)
      errors.date = `We need two full days to bake. The first pickup day is ${firstPickup(today)}.`;
    else if (new Date(day).getUTCDay() === SETTINGS.closedWeekday) errors.date = "We are closed on Mondays. Choose another day.";

    if (!oneLine(order.name)) errors.name = "Enter your name.";
    if (String(order.phone || "").replace(/\D/g, "").length < 7) errors.phone = "Enter a phone number with at least 7 digits.";
    return errors;
  }

  function oneLine(text) {
    const line = String(text || "").replace(/\s+/g, " ").trim().slice(0, 100);
    // Half an emoji, left by the cut or already in the text, cannot be encoded in a link.
    return line.replace(/[\uD800-\uDFFF]/gu, "").trim();
  }

  function orderText(order) {
    const lines = SETTINGS.menu
      .filter((item) => quantity(order.quantities[item.id]) > 0)
      .map((item) => `${quantity(order.quantities[item.id])} x ${item.name}`);
    return [
      "Pre-order", "", ...lines, "",
      `Total: ${money(totalCents(order.quantities))} (pay in the shop)`,
      `Pickup: ${order.date}`, `Name: ${oneLine(order.name)}`, `Phone: ${oneLine(order.phone)}`,
    ].join("\r\n");
  }

  function mailLink(order) {
    const subject = encodeURIComponent(`Pre-order for ${order.date}`);
    return `mailto:${SETTINGS.email}?subject=${subject}&body=${encodeURIComponent(orderText(order))}`;
  }

  const api = { SETTINGS, firstPickup, localDay, mailLink, money, orderText, totalCents, validate };
  if (typeof module !== "undefined") module.exports = api;
  else root.Orders = api;
})(typeof window === "undefined" ? globalThis : window);
