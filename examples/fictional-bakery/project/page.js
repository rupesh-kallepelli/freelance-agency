// Connects the form to the order rules.
(function () {
  "use strict";
  const { SETTINGS, firstPickup, localDay, mailLink, money, orderText, totalCents, validate } = window.Orders;
  const form = document.getElementById("order");
  const menu = document.getElementById("menu");
  const result = document.getElementById("result");
  const announce = document.getElementById("announce");
  const today = () => localDay(new Date());

  for (const item of SETTINGS.menu) {
    const row = document.createElement("div");
    row.className = "item";
    const label = document.createElement("label");
    label.htmlFor = item.id;
    label.textContent = item.name;
    const price = document.createElement("span");
    price.className = "price";
    price.textContent = money(item.cents);
    const input = document.createElement("input");
    Object.assign(input, { id: item.id, name: item.id, type: "number", min: 0, max: SETTINGS.maxPerItem, step: 1, value: 0, inputMode: "numeric" });
    const error = document.createElement("p");
    error.id = `${item.id}-error`;
    error.className = "error";
    input.setAttribute("aria-describedby", error.id);
    row.append(label, price, input, error);
    menu.append(row);
  }
  form.elements.date.min = firstPickup(today());

  function read() {
    const value = (name) => form.elements[name].value;
    return {
      // A number box reports "" for text it cannot read, so check that separately.
      quantities: Object.fromEntries(SETTINGS.menu.map((i) => [i.id, form.elements[i.id].validity.badInput ? "bad" : value(i.id)])),
      date: value("date"), name: value("name"), phone: value("phone"),
    };
  }

  function showTotal() {
    document.getElementById("total").textContent = money(totalCents(read().quantities));
  }

  // After Back or a reload the browser restores the quantities without an input event.
  window.addEventListener("pageshow", showTotal);

  form.addEventListener("input", () => {
    showTotal();
    announce.textContent = "";
    result.hidden = true; // the prepared email no longer matches the form
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const order = read();
    const errors = validate(order, today());
    const fields = [...SETTINGS.menu.map((i) => i.id), "date", "name", "phone"];
    for (const field of fields) {
      document.getElementById(`${field}-error`).textContent = errors[field] || "";
      form.elements[field].setAttribute("aria-invalid", String(Boolean(errors[field])));
    }
    const first = fields.find((field) => errors[field]);
    result.hidden = Boolean(first);
    announce.textContent = "";
    if (first) {
      // Moving focus reads the linked error. If focus is already there, say it instead.
      if (document.activeElement === form.elements[first]) announce.textContent = errors[first];
      else form.elements[first].focus();
      return;
    }
    document.getElementById("text").textContent = orderText(order);
    document.getElementById("send").href = mailLink(order);
    document.getElementById("result-title").focus();
  });
})();
