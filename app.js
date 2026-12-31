"use strict";
const $ = selector => document.querySelector(selector);
const money = amount => amount.toLocaleString("en-US", {style:"currency", currency:"USD"});
const signed = value => (value > 0 ? "+" : "") + money(value);
const tone = value => value < 0 ? "down" : "up";
let snapshot;
let historyMode = false;

function alien(canvas, ink, background) {
  const ctx = canvas.getContext("2d");
  if (background) {
    ctx.fillStyle = background;
    ctx.fillRect(0, 0, 15, 15);
    ctx.translate(2, 3);
  }
  ctx.fillStyle = ink;
  const rows = ["00100000100","00010001000","00111111100","01111111110",
                "11100100111","11111111111","10111111101","10010001001","00100000100"];
  rows.forEach((row, y) => [...row].forEach((bit, x) => {
    if (bit === "1") ctx.fillRect(x, y, 1, 1);
  }));
}

function chart(index) {
  if (!snapshot) return;
  const values = snapshot.curve;
  const canvas = $("#chart");
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const bottom = height - 30;
  const low = Math.floor(Math.min(...values) / 10) * 10;
  const high = Math.ceil(Math.max(...values) / 10) * 10;
  const x = i => 52 + (width - 68) * i / (values.length - 1);
  const y = v => bottom - (v - low) / (high - low) * (bottom - 12);
  ctx.font = "12px Arial";
  ctx.fillStyle = "#757189";
  for (let i = 0; i <= 4; i++) {
    const tick = low + i * (high - low) / 4;
    ctx.fillText("$" + Math.round(tick), 0, y(tick) + 4);
    ctx.fillStyle = "#eeecf5";
    ctx.fillRect(52, y(tick), width - 68, 1);
    ctx.fillStyle = "#757189";
  }
  ctx.textAlign = "center";
  for (let day = 0; day <= 7; day++) ctx.fillText("D" + day, x(day * 24), height - 6);
  ctx.beginPath();
  values.forEach((v, i) => ctx.lineTo(x(i), y(v)));
  ctx.lineWidth = 2.5;
  ctx.lineJoin = "round";
  ctx.strokeStyle = "#6947ea";
  ctx.stroke();
  ctx.lineTo(x(values.length - 1), bottom);
  ctx.lineTo(x(0), bottom);
  const gradient = ctx.createLinearGradient(0, 0, 0, bottom);
  gradient.addColorStop(0, "#9776ff66");
  gradient.addColorStop(1, "#9776ff02");
  ctx.fillStyle = gradient;
  ctx.fill();
  const i = index ?? values.length - 1;
  ctx.beginPath();
  ctx.arc(x(i), y(values[i]), 5, 0, Math.PI * 2);
  ctx.fillStyle = "#6947ea";
  ctx.fill();
  $("#point").textContent = "Hour " + i + " · " + money(values[i]);
}

function table(closed) {
  if (!snapshot) return;
  historyMode = closed;
  const colors = {MOKI:"#ffce89",BLOOP:"#a7ddff",KIKO:"#ffb6cd",PUFF:"#b1f2cf",ZIG:"#cbbaff",TOFU:"#ffeb8c"};
  const items = closed ? snapshot.trades : snapshot.positions;
  $("#open").setAttribute("aria-pressed", !closed);
  $("#closed").setAttribute("aria-pressed", closed);
  const headers = ["Coin","Opened","Entry",...(closed ? ["Closed","Exit","Reason"] : ["Mark","Value"]), "P&L"];
  $("thead").replaceChildren();
  const head = $("thead").insertRow();
  for (const title of headers) {
    const cell = document.createElement("th");
    cell.textContent = title;
    head.append(cell);
  }
  $("tbody").replaceChildren();
  for (const item of items) {
    const row = $("tbody").insertRow();
    const fields = closed ? ["H" + item.closed, item.exit.toFixed(4), item.reason]
                          : [item.mark.toFixed(4), money(snapshot.size + item.pnl)];
    for (const value of [item.coin, "H" + item.opened, item.entry.toFixed(4), ...fields, signed(item.pnl)]) {
      row.insertCell().textContent = value;
    }
    const icon = document.createElement("canvas");
    icon.width = icon.height = 15;
    alien(icon, "#302a4a", colors[item.coin]);
    row.cells[0].prepend(icon);
    row.lastChild.className = tone(item.pnl);
  }
  if (!items.length) {
    const empty = $("tbody").insertRow().insertCell();
    empty.colSpan = headers.length;
    empty.textContent = "No positions in this view.";
  }
  $(".scroll").scrollTop = 0;
}

async function run() {
  $("#run").disabled = true;
  $("#status").textContent = "Replaying…";
  try {
    const params = new URLSearchParams({size:$("#size").value, trigger:$("#trigger").value});
    const response = await fetch("/api/demo?" + params);
    if (!response.ok) throw new Error();
    snapshot = await response.json();
    $("#equity").textContent = money(snapshot.curve.at(-1));
    $("#pnl").textContent = signed(snapshot.pnl);
    $("#pnl").className = tone(snapshot.pnl);
    $("#wins").textContent = snapshot.winRate?.toFixed(1) + "%";
    $("#dd").textContent = snapshot.drawdown.toFixed(2) + "%";
    $("#open").textContent = "Open positions (" + snapshot.positions.length + ")";
    $("#closed").textContent = "Trade history (" + snapshot.trades.length + ")";
    chart();
    table(historyMode);
    $("#status").textContent = "Applied · $" + snapshot.size + " at +" + snapshot.trigger + "%";
  } catch {
    $("#status").textContent = "Replay failed. Check the local server and retry.";
  } finally {
    $("#run").disabled = false;
  }
}

alien($("nav canvas"), "#6745eb");
$("#open").onclick = () => table(false);
$("#closed").onclick = () => table(true);
$("#run").onclick = run;
$("#chart").onpointermove = event => {
  const fraction = (event.offsetX - 52) / (event.currentTarget.clientWidth - 68);
  chart(Math.round(Math.max(0, Math.min(1, fraction)) * 168));
};
$("#chart").onpointerleave = () => chart();
window.onresize = () => chart();
run();
