const byId = id => document.getElementById(id)
const metro = byId("metro")
const fixed = byId("fixed")
const tidy = name => name.replace(" (Metropolitan Area)", "")
const dollars = new Intl.NumberFormat("en-US", {style: "currency", currency: "USD"})
const traffic = new Intl.NumberFormat("en-US", {minimumFractionDigits: 1, maximumFractionDigits: 1})

function draw(group) {
  const {fixed, city, options, gap, market} = group
  const first = options[0], last = options.at(-1)
  byId("group-title").textContent = fixed + " ↔ " + tidy(city)
  const diff = document.createElement("strong")
  diff.textContent = dollars.format(gap)
  byId("group-gap").replaceChildren(diff, " between " + first.code + " and " + last.code)
  const rows = byId("routes")
  const links = byId("out")
  rows.replaceChildren()
  links.replaceChildren()
  const today = Date.now()
  const day = offset => new Date(today + offset * 86400000).toISOString().slice(0,10)
  const dates = {start: day(30), end: day(36)}
  for (const route of options) {
    const row = rows.insertRow()
    const code = document.createElement("th")
    code.scope = "row"
    code.textContent = route.code
    row.append(code)
    const bar = document.createElement("span")
    bar.className = "bar"
    bar.style.width = (100 * route.fare / last.fare) + "%"
    const price = document.createElement("b")
    price.textContent = dollars.format(route.fare)
    row.insertCell().append(bar, price)
    row.insertCell().textContent = traffic.format(route.daily)

    const body = {origin: fixed, destination: route.code, departure_date_range: dates, adults: 1, market: "US"}
    const fragment = new URLSearchParams({endpoint: "cheapest-dates", p: btoa(JSON.stringify(body))})
    const link = document.createElement("a")
    link.href = "https://ignav.com/playground#" + fragment
    link.textContent = fixed + " → " + route.code + " ↗"
    link.target = "_blank"
    link.rel = "noopener"
    link.setAttribute("aria-label", "Open " + fixed + " to " + route.code + " in Ignav Playground, new tab")
    links.append(link)
  }
  const playground = byId("live-note").querySelector("a")
  byId("live-note").replaceChildren("Open a one-way fare calendar in the ", playground, " for one adult, " +
    dates.start + " to " + dates.end + ". Adjust the dates there and run the search when ready. Each route opens in a new tab.")
  byId("permalink").href = "#compare-" + market + "-" + fixed
  byId("share").hidden = false
}

async function start() {
  const response = await fetch("comparisons.json")
  if (!response.ok) throw Error("Missing comparison data")
  const groups = await response.json()
  const names = new Map(groups.map(g => [g.market, tidy(g.city)]))
  for (const [key, label] of [...names].sort((a, b) => a[1].localeCompare(b[1], "en"))) {
    metro.add(new Option(label, key))
  }
  const lookup = () => groups.find(g => g.market === metro.value && g.fixed === fixed.value)
  function showMarket(market, airport) {
    metro.value = market
    const choices = groups.filter(g => g.market === market)
    fixed.replaceChildren(...choices.map(g => new Option(g.fixed + " · " + tidy(g.home), g.fixed)))
    fixed.value = choices.some(g => g.fixed === airport) ? airport : choices[0].fixed
    draw(lookup())
  }
  function openLink() {
    const match = /^#compare-(\d+)-([A-Z]{3})$/.exec(location.hash)
    if (!match || !groups.some(g => g.market === match[1] && g.fixed === match[2])) return false
    showMarket(match[1], match[2])
    byId("compare").scrollIntoView()
    return true
  }
  function updateUrl() {
    history.replaceState(null, "", byId("permalink").hash)
  }
  metro.addEventListener("change", () => { showMarket(metro.value, fixed.value); updateUrl() })
  fixed.addEventListener("change", () => { draw(lookup()); updateUrl() })
  addEventListener("hashchange", openLink)
  byId("controls").hidden = false
  if (!openLink()) showMarket("30852", "BOS")
}

start().catch(() => {
  byId("load").textContent = "Couldn’t load the selector. The downloadable files below cover all 561 comparisons."
})
