const byId = id => document.getElementById(id)
const city = byId("city")
const quarter = byId("quarter")
const reverse = byId("reverse")
const route = pair => pair.replace("-", "–")
const short = value => value.split(",")[0]
const key = g => g.market_1 + "-" + g.market_2
const title = g => short(g.city_1) + " ↔ " + short(g.city_2)
const display = q => q.split("-").reverse().join(" ")
const passengers = new Intl.NumberFormat("en-US", {maximumFractionDigits: 1})
const day = offset => new Date(Date.now() + offset * 86400000).toISOString().slice(0, 10)

function links(g) {
  const dates = {start: day(30), end: day(36)}
  byId("dates").textContent = "The date range is " + dates.start + " to " + dates.end + "."
  byId("out").replaceChildren(...g.starts.map(s => {
    const codes = s.start.split("-")
    const [origin, destination] = reverse.checked ? codes.reverse() : codes
    const body = {origin, destination, departure_date_range: dates, adults: 1, market: "US"}
    const link = document.createElement("a")
    link.href = "https://ignav.com/playground#" + new URLSearchParams({endpoint: "cheapest-dates", p: btoa(JSON.stringify(body))})
    link.target = "_blank"
    link.rel = "noopener"
    link.textContent = origin + " → " + destination + " ↗"
    link.setAttribute("aria-label", "Open " + origin + " to " + destination + " in Ignav Playground, new tab")
    return link
  }))
}

function detail(g, s) {
  for (const button of byId("matrix").querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(button.value === s.start))
  }
  byId("context").textContent = display(g.quarter) + " / " + route(s.start)
  let result = "The starting pair already had the lowest average."
  if (s.lower_only_with_two) {
    result = "Every single change raised the average. Changing both lowered it by $" + s.gap_usd + "."
  } else if (s.best_any_pair === s.best_one_change) {
    result = "Changing one airport reached the lowest average, a drop of $" + s.gap_usd + "."
  } else if (s.best_any_pair !== s.start) {
    result = "One change lowered the average. Changing both lowered it another $" + s.missed_usd + "."
  }
  byId("finding").textContent = result
  byId("steps").replaceChildren()
  for (const [name, pair, price] of [
    ["Starting pair", s.start, s.mean_usd],
    ["Best single change", s.best_one_change, s.one_change_usd],
    ["Lowest in grid", s.best_any_pair, s.minimum_usd],
  ]) {
    const term = document.createElement("dt")
    term.textContent = name
    const value = document.createElement("dd")
    value.textContent = route(pair) + "  $" + price
    byId("steps").append(term, value)
  }
  byId("traffic").textContent = route(s.start) + " averaged " + passengers.format(s.daily_passengers) + " passengers per day."
  byId("permalink").href = "#" + g.quarter + "-" + s.start
}

function heading(row, text, scope) {
  const th = document.createElement("th")
  th.scope = scope
  th.textContent = text
  row.append(th)
}

function draw(g, start) {
  const labels = byId("labels")
  const matrix = byId("matrix")
  // Put the longer axis on the left so small screens never need four fare columns.
  const swap = g.codes_1.length < g.codes_2.length
  const [rows, cols] = swap ? [g.codes_2, g.codes_1] : [g.codes_1, g.codes_2]
  byId("caption").textContent = title(g) + " · mean each way"
  labels.replaceChildren()
  const head = labels.insertRow()
  heading(head, "USD", "col")
  for (const b of cols) heading(head, b, "col")
  matrix.replaceChildren()
  for (const a of rows) {
    const row = matrix.insertRow()
    heading(row, a, "row")
    for (const b of cols) {
      const pair = swap ? b + "-" + a : a + "-" + b
      const s = g.starts.find(item => item.start === pair)
      const button = document.createElement("button")
      button.type = "button"
      button.value = pair
      const lowest = pair === s.best_any_pair
      button.textContent = "$" + s.mean_usd
      if (lowest) {
        button.className = "low"
        const tag = document.createElement("small")
        tag.textContent = "Lowest"
        button.append(tag)
      }
      button.setAttribute("aria-label", route(pair) + ", $" + s.mean_usd + (lowest ? ", lowest in grid" : ""))
      button.addEventListener("click", () => {
        detail(g, s)
        history.replaceState(null, "", byId("permalink").hash)
      })
      row.insertCell().append(button)
    }
  }
  const outside = [...g.outside_1, ...g.outside_2]
  byId("excluded").textContent = outside.length
    ? "Codes seen in the wider data that did not qualify here include " + outside.join(", ") + "."
    : "All codes seen for these two markets across the three extracts qualified here."
  detail(g, start)
  links(g)
}

async function load() {
  const response = await fetch("grids.json")
  if (!response.ok) throw Error("No data")
  const grids = await response.json()
  const markets = new Map(grids.map(g => [key(g), title(g)]))
  for (const [value, name] of [...markets].sort((a,b) => a[1].localeCompare(b[1], "en"))) {
    city.add(new Option(name, value))
  }
  const choices = () => grids.filter(g => key(g) === city.value)
  const current = () => choices().find(g => g.quarter === quarter.value)
  function choose(g, pair) {
    city.value = key(g)
    quarter.replaceChildren(...choices().reverse().map(v => new Option(display(v.quarter), v.quarter)))
    quarter.value = g.quarter
    const selected = g.starts.find(s => s.start === pair) ?? g.starts.find(s => s.lower_only_with_two) ?? g.starts[0]
    draw(g, selected)
  }
  function readLink() {
    const id = location.hash.slice(1)
    const grid = grids.find(g => g.starts.some(s => g.quarter + "-" + s.start === id))
    if (!grid) return false
    choose(grid, id.slice(8))
    byId("compare").focus({preventScroll: true})
    byId("compare").scrollIntoView()
    return true
  }
  city.addEventListener("change", () => {
    choose(current() ?? choices().at(-1))
    history.replaceState(null, "", byId("permalink").hash)
  })
  quarter.addEventListener("change", () => {
    choose(current(), byId("matrix").querySelector('[aria-pressed="true"]').value)
    history.replaceState(null, "", byId("permalink").hash)
  })
  reverse.addEventListener("change", () => links(current()))
  addEventListener("hashchange", readLink)
  for (const link of document.querySelectorAll('.columns a[href^="#20"]')) {
    link.addEventListener("click", () => { if (location.hash === link.hash) readLink() })
  }
  byId("tool").hidden = false
  byId("loading").hidden = true
  if (!readLink()) choose(grids.find(g => g.quarter === "2026-Q1" && key(g) === "30977-30194"), "ORD-DAL")
}

load().catch(() => {
  byId("tool").hidden = true
  byId("loading").hidden = false
  byId("loading").textContent = "The selector couldn’t load. Download the files below to see all 138 starts."
})
