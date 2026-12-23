"use strict";
const byId = id => document.getElementById(id);
const fmt = n => n.toLocaleString("en-US", {minimumFractionDigits:2, maximumFractionDigits:2});
const count = n => n.toLocaleString("en-US");
const rate = ([total, contacts]) => 100 * contacts / total;
const names = {all:"All sources", other:"Other sources", recommendations:"Recommendations", search:"Search"};
const plot = byId("plot");
const filters = document.querySelectorAll("[data-source]");
let selected = 2;

function draw(source) {
  const values = REPORT.sources[source];
  const rates = values.map(rate);
  const label = i => i === 9 ? "10+" : String(i+1);
  const description = i => label(i) + (i === 0 ? " view" : " views") + " · " + fmt(rates[i]) + "% · " +
      count(values[i][1]) + " contacts in " + count(values[i][0]) + " rows";
  for (const b of filters) b.setAttribute("aria-pressed", b.dataset.source === source);
  byId("sample").textContent = names[source] + " · N = " + count(values.reduce((acc,p) => acc+p[0],0));
  byId("gap").innerHTML = "+" + fmt(rates[2]-rates[1]) + " <small>pp</small>";
  byId("two").textContent = fmt(rates[1]) + "%";
  byId("three").textContent = fmt(rates[2]) + "%";
  const points = rates.map((p,i) => (10*i) + "," + (100-p)).join(" ");
  const scale = [0,25,50,75,100];
  plot.innerHTML = `<svg viewBox="0 0 90 100" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="wash" x1="0" x2="0" y1="0" y2="1">
      <stop stop-color="#304cf5" stop-opacity=".16"/><stop offset="1" stop-color="#304cf5" stop-opacity=".01"/>
    </linearGradient></defs>
    ${scale.map(v => '<path d="M0 '+v+'H90" stroke="#dce1ec" vector-effect="non-scaling-stroke"/>').join("")}
    <polygon points="0,100 ${points} 90,100" fill="url(#wash)"/>
    <polyline points="${points}" vector-effect="non-scaling-stroke" fill="none" stroke="#304cf5" stroke-width="3.5" stroke-linejoin="round"/>
    <path d="M10 ${100-rates[1]} L20 ${100-rates[2]}" stroke="#304cf5" stroke-width="7" vector-effect="non-scaling-stroke"/>
  </svg>` + scale.map(v => '<span aria-hidden="true" class="tick" style="top:'+v+'%">'+(100-v)+'%</span>').join("");
  function pick(i) {
    selected = i;
    [...plot.querySelectorAll("button")].forEach((b,j) => b.setAttribute("aria-pressed",j===i));
    byId("detail").textContent = description(i);
  }
  rates.forEach((v,i) => {
    const button = document.createElement("button");
    button.style.left = (i*100/9)+"%";
    button.style.setProperty("--y",(100-v)+"%");
    button.innerHTML = "<span>"+label(i)+"</span>";
    button.setAttribute("aria-label",description(i));
    for (const event of ["click","focus","mouseenter"]) button.addEventListener(event,() => pick(i));
    plot.appendChild(button);
  });
  pick(selected);
  byId("rows").innerHTML = values.map(([n,c],i) =>
    `<tr><td>${label(i)}</td><td>${count(n)}</td><td>${count(c)}</td><td>${fmt(rates[i])}%</td></tr>`).join("");
}

for (const b of filters) b.addEventListener("click",() => draw(b.dataset.source));
draw("all");
const m = REPORT.matched;
const checks = {same:m.same_3-m.same_2,prev:m.previous_3-m.previous_2,few:REPORT.breadth[0],many:REPORT.breadth[1]};
for (const [id,n] of Object.entries(checks)) {
  byId(id).style.setProperty("--w",2*n+"%");
  byId(id).querySelector("b").textContent = fmt(n)+" pp";
}
