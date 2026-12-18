// Run: node test_matcher.js   (after python3 build.py)
const fs = require("fs");
const path = require("path");
const M = require("./matcher.js");
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "word_matrix.json"), "utf8"));
const idx = M.build(data.TERMS);
const names = {};
data.ITEMS.forEach(i => (names[i.id] = i.n));

// [query, item id that must appear within the top N results, N]
const cases = [
  ["knife", "knife", 1], ["knife", "huntknife", 4], ["knives", "knife", 3],
  ["samsung galaxy", "phone", 1], ["Samsung Galaxy S24 Ultra", "phone", 1], ["samsng galxy", "phone", 2],
  ["iphone 15 pro max", "phone", 1], ["galaxy s24 ultra", "phone", 2], ["huawei", "phone", 2],
  ["macbook", "laptop", 1], ["airpods", "wearable", 1], ["gopro", "camera", 1], ["jbl", "speaker", 1],
  ["power bank", "powerbank", 1], ["powerbnk", "powerbank", 2], ["anker", "powerbank", 1],
  ["vape", "vape", 1], ["elf bar", "vape", 1], ["hoverboard", "hoverboard", 1],
  ["biltong", "meat", 1], ["droewors", "meat", 1], ["droëwors", "meat", 1], ["chocolate", "food", 1],
  ["peanut butter", "wetfood", 1], ["wine", "alc24", 1], ["johnnie walker", "alc70", 1], ["whisky", "alc70", 1],
  ["perfume", "toiletries", 1], ["nivea", "toiletries", 1], ["shampoo", "toiletries", 1],
  ["baby formula", "babyfood", 1], ["nan", "babyfood", 1], ["insulin", "syringe", 2], ["panado", "medicine", 1],
  ["glock", "firearm", 1], ["pistol", "firearm", 1], ["ammo", "ammo", 1], ["pepper spray", "pepper", 1],
  ["taser", "stungun", 1], ["nerf", "toygun", 1], ["scissors", "scissors", 1], ["stanley knife", "boxcutter", 3],
  ["screwdriver", "handtools", 1], ["hammer", "handtools", 1], ["drill", "drill", 1], ["razor", "razorblade", 1],
  ["golf", "golf", 1], ["titleist", "golf", 2], ["cricket bat", "bat", 1], ["hockey stick", "sticks", 1],
  ["lighter", "lighter", 1], ["zippo", "lighter", 2], ["cadac", "flammable", 1], ["petrol", "flammable", 1],
  ["fireworks", "fireworks", 1], ["christmas cracker", "crackers", 1], ["samsung tv", "tv", 1], ["television", "tv", 1],
  ["lion matches", "safematch", 1], ["dry ice", "dryice", 1],
];
let fail = 0;
for (const [q, id, n] of cases) {
  const r = M.search(idx, q, 8);
  const pos = r.findIndex(x => x.id === id);
  const ok = pos > -1 && pos < n;
  if (!ok) fail++;
  console.log((ok ? "ok   " : "FAIL ") + JSON.stringify(q).padEnd(28) + "-> " + r.slice(0, 4).map(x => x.id + ":" + Math.round(x.score)).join(", "));
}
// everyday goods and brands added later
const extra = [["vase", "everyday", 1], ["birthday card", "everyday", 1], ["teddy bear", "everyday", 1], ["nike", "everyday", 1],
  ["iphone 17 pro", "phone", 1], ["thinkpad x1 carbon", "laptop", 1], ["elf bar bc5000", "vape", 1], ["20000mah", "powerbank", 1],
  ["castle lager", "alc24", 1], ["jack daniels", "alc70", 1], ["coca cola", "toiletries", 1], ["lynx africa", "toiletries", 1],
  ["xylophone", "instrument_small", 1], ["machete", "huntknife", 1]];
for (const [q, id, n] of extra) {
  const r = M.search(idx, q, 8);
  const pos = r.findIndex(x => x.id === id);
  const ok = pos > -1 && pos < n;
  if (!ok) fail++;
  console.log((ok ? "ok   " : "FAIL ") + JSON.stringify(q).padEnd(28) + "-> " + r.slice(0, 4).map(x => x.id + ":" + Math.round(x.score)).join(", "));
}
// searches that match nothing: exact search must stay empty, closest() must still give an answer for anything that looks like a thing
const known = {};
data.ITEMS.forEach(i => (known[i.id] = 1));
M.HINTS.forEach(h => h[1].forEach(id => { if (!known[id]) { fail++; console.log("FAIL hint points to unknown item " + id); } }));
for (const q of ["zzzzqx", "a"]) {
  const r = M.search(idx, q, 8);
  const ok = r.length === 0;
  if (!ok) fail++;
  console.log((ok ? "ok   " : "FAIL ") + JSON.stringify(q).padEnd(28) + "-> exact search empty");
}
const fallback = [["rechargeable fan", "spare100"], ["glittery spray thing", "toiletries"], ["sharp pointy thing", "knife"],
  ["wooden duck whistle", "instrument_small"], ["petrol can", "flammable"], ["flavoured liquid", "toiletries"],
  ["smoothy", "toiletries"], ["moonlight lamp battery", "spare100"], ["grandmas ashes", null], ["qwzxv blorf", null]];
for (const [q, id] of fallback) {
  const c = M.closest(idx, q, 6, known);
  const ids = c.results.map(r => r.id);
  const ok = id ? ids.indexOf(id) > -1 : true;
  if (!ok) fail++;
  console.log((ok ? "ok   " : "FAIL ") + JSON.stringify(q).padEnd(28) + "-> " + c.tier + ": " + (ids.join(", ") || "(none)"));
}
console.log(fail ? fail + " failed" : "all passed", "of", cases.length + extra.length + 2 + fallback.length);
process.exit(fail ? 1 : 0);
