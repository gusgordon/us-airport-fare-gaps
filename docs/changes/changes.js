const el = id => document.getElementById(id)
const metro = el("metro")
const fixed = el("fixed")
const slider = el("gap")
const tidy = city => city.replace(" (Metropolitan Area)", "")
const format = n => n.toLocaleString("en-US")
const leader = (group, q) => group.airports.find(a => a.within[q] === 0).code
const label = group => group.fixed + " ↔ " + tidy(group.city)

function element(tag, text, cls) {
  const node = document.createElement(tag)
  node.textContent = text
  if (cls) node.className = cls
  return node
}

function table(group) {
  el("route").textContent = label(group)
  el("sequence").textContent = "Lowest average  " + [0, 1, 2].map(q => leader(group, q)).join(" → ")
  el("detail").href = "../#compare-" + group.market + "-" + group.fixed
  const body = el("rows")
  body.replaceChildren()
  for (const a of group.airports) {
    const row = body.insertRow()
    const code = element("th", a.code)
    code.scope = "row"
    row.append(code)
    a.fares.forEach((fare, q) => {
      const td = row.insertCell()
      if (a.within[q] === 0) {
        td.className = "low"
        td.append(element("span", "Lowest ", "sr"))
      }
      td.append("$" + fare)
    })
  }
}

function watch(groups, selected) {
  const k = Number(slider.value)
  el("amount").value = "$" + k
  slider.setAttribute("aria-valuetext", "$" + k)
  el("case").textContent = label(selected) + " at $" + k
  el("steps").replaceChildren()
  let kept = 0, found = 0, covered = 0
  for (const g of groups) {
    for (const q of [0, 1]) {
      const keep = g.airports.filter(a => a.within[q] <= k)
      const next = leader(g, q + 1)
      const hit = keep.some(a => a.code === next)
      kept += keep.length
      if (hit) {
        found++
        if (next !== leader(g, q)) covered++
      }
      if (g === selected) {
        const example = document.createElement("div")
        if (!hit) example.className = "miss"
        example.append(
          element("h4", q === 0 ? "Q3 → Q4 2025" : "Q4 2025 → Q1 2026"),
          element("p", "Keep " + keep.map(a => a.code).join(", ")),
          element("strong", next + (hit ? " included" : " missed"))
        )
        el("steps").append(example)
      }
    }
  }
  el("kept").textContent = format(kept)
  el("hits").textContent = format(found)
  el("covered").textContent = format(covered)
  const extra = kept - groups.length * 2
  const misses = groups.length * 2 - found
  const trade = k === 0 ? "You kept only the previous leader." :
    "At $" + k + ", that’s " + format(extra) + " more choices than keeping only the previous leader."
  el("trade").textContent = trade + " The list missed the next leader " +
    (misses === 1 ? "once." : misses + " times.")
  const suffix = [selected.market, selected.fixed, k].join("-")
  el("share-route").href = "#route-" + suffix
  el("share-watch").href = "#watch-" + suffix
}

async function start() {
  const response = await fetch("panels.json")
  if (!response.ok) throw Error("Missing comparison data")
  const groups = await response.json()
  const names = new Map(groups.map(g => [g.market, tidy(g.city)]))
  for (const [key, name] of [...names].sort((a, b) => a[1].localeCompare(b[1], "en"))) {
    metro.add(new Option(name, key))
  }
  const lookup = (market, airport) => groups.find(g => g.market === market && g.fixed === airport)
  const current = () => lookup(metro.value, fixed.value)
  function choose(market, airport) {
    metro.value = market
    const choices = groups.filter(g => g.market === market)
    fixed.replaceChildren(...choices.map(g => new Option(g.fixed + " · " + tidy(g.home), g.fixed)))
    fixed.value = lookup(market, airport) ? airport : choices[0].fixed
    table(current())
    watch(groups, current())
  }
  function openLink() {
    const match = /^#(watch|route)-(\d+)-([A-Z]{3})-(\d{1,3})$/.exec(location.hash)
    if (!match || !lookup(match[2], match[3]) || Number(match[4]) > 100) return false
    slider.value = match[4]
    choose(match[2], match[3])
    el(match[1] === "watch" ? "watch" : "compare").scrollIntoView()
    return true
  }
  function update(view) {
    if (view === "route") choose(metro.value, fixed.value)
    else watch(groups, current())
    history.replaceState(null, "", el("share-" + view).hash)
  }
  metro.addEventListener("change", () => update("route"))
  fixed.addEventListener("change", () => update("route"))
  slider.addEventListener("input", () => update("watch"))
  addEventListener("hashchange", openLink)
  document.querySelector(".columns").addEventListener("click", event => {
    if (event.target.hash === location.hash) openLink()
  })
  for (const id of ["controls", "slider", "share-route", "share-watch"]) el(id).hidden = false
  if (!openLink()) choose("32457", "LAS")
}

start().catch(() => {
  el("load").textContent = "Couldn’t load the interactive data. The downloads below cover all 441 groups."
})
