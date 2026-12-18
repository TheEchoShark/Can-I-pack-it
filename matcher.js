/* Closest-match search over the word matrix. Works in the browser and in Node. */
(function (root) {
  function norm(s) {
    return String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/['’]/g, "").replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").trim();
  }
  // Edit distance with an early exit once it must exceed max.
  function lev(a, b, max) {
    var m = a.length, n = b.length, i, j, prev = [], cur, lo, d;
    if (max == null) max = 99;
    if (Math.abs(m - n) > max) return max + 1;
    for (j = 0; j <= n; j++) prev[j] = j;
    for (i = 1; i <= m; i++) {
      cur = [i]; lo = i;
      for (j = 1; j <= n; j++) {
        d = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
        cur[j] = d; if (d < lo) lo = d;
      }
      if (lo > max) return max + 1;
      prev = cur;
    }
    return prev[n];
  }
  function tokSim(q, t) {
    if (q === t) return 1;
    if (t.indexOf(q) === 0) return q.length >= 2 ? 0.96 : 0.5;
    if (q.length < 4) return 0;
    var maxd = Math.floor(q.length * 0.2) + 1;
    var d1 = lev(q, t, maxd), d2 = lev(q, t.slice(0, q.length), maxd);
    var s = d1 > maxd ? 0 : 1 - d1 / Math.max(q.length, t.length);
    var sp = d2 > maxd ? 0 : (1 - d2 / q.length) * 0.92;
    var best = Math.max(s, sp);
    return best >= 0.8 ? best : 0;
  }
  var KIND = { item: 0, synonym: 1, brand: 2 };
  // Every distinct word is stored once; each term refers to its words by number.
  function build(terms) {
    var U = [], pos = {};
    var entries = terms.map(function (r) {
      var n = norm(r.t), w = n.split(" ").map(function (x) {
        if (pos[x] === undefined) { pos[x] = U.length; U.push(x); }
        return pos[x];
      });
      return { t: r.t, i: r.i, k: r.k, n: n, w: w };
    });
    entries.U = U;
    return entries;
  }
  function scoreTerm(nq, qw, sims, e) {
    var nt = e.n;
    if (nq === nt) return 100;
    if (nt.indexOf(nq) === 0) return 90 - Math.min(8, (nt.length - nq.length) * 0.3);
    if (nt.length >= 2 && (" " + nq + " ").indexOf(" " + nt + " ") > -1) return 88 - Math.min(8, (nq.length - nt.length) * 0.2);
    var sum = 0, hit = 0, k, j, best, s, w = e.w;
    for (k = 0; k < qw.length; k++) {
      best = 0;
      for (j = 0; j < w.length; j++) { s = sims[k][w[j]]; if (s > best) best = s; }
      if (best >= 0.75) { sum += best; hit++; }
    }
    if (hit === qw.length) {
      return 40 + 48 * (sum / hit) - Math.min(6, Math.max(0, nt.length - nq.length) * 0.15);
    }
    if (hit >= 1 && qw.length > 1 && hit / qw.length >= 0.5) {
      return 25 + 35 * (hit / qw.length) * (sum / hit);
    }
    return 0;
  }
  function wordSims(index, qw) {
    var U = index.U, out = [], k, j, a;
    for (k = 0; k < qw.length; k++) {
      a = new Float32Array(U.length);
      for (j = 0; j < U.length; j++) a[j] = tokSim(qw[k], U[j]);
      out.push(a);
    }
    return out;
  }
  function search(index, query, limit, threshold) {
    var nq = norm(query);
    if (nq.length < 2) return [];
    var qw = nq.split(" "), sims = wordSims(index, qw), bestById = {}, n, e, s, b;
    for (n = 0; n < index.length; n++) {
      e = index[n];
      s = scoreTerm(nq, qw, sims, e);
      if (s <= 0) continue;
      b = bestById[e.i];
      if (!b || s > b.score || (s === b.score && KIND[e.k] < KIND[b.kind])) bestById[e.i] = { id: e.i, term: e.t, kind: e.k, score: s };
    }
    var out = Object.keys(bestById).map(function (k) { return bestById[k]; })
      .filter(function (r) { return r.score >= (threshold == null ? 45 : threshold); });
    out.sort(function (a, b) { return b.score - a.score || KIND[a.kind] - KIND[b.kind] || a.term.length - b.term.length; });
    return out.slice(0, limit || 8);
  }
  // ---- Closest match for searches that match nothing ----
  var HINTS = [
    [/batter|lithium|charg|rechargeable|electr|cordless|usb|wireless|bluetooth|gadget|device|solar|led |power/, ["spare100", "powerbank"], "Looks like it may contain a battery"],
    [/spray|aerosol|foam|mist|deodor|perfum|scent|fragranc/, ["toiletries", "flammable"], "Looks like a spray or aerosol"],
    [/liquid|gel|cream|lotion|oil|paste|sauce|juice|drink|water|syrup|soup|shampoo|bottle|jar|paint|glue|ink|cleaner/, ["toiletries", "wetfood"], "Looks like a liquid, gel or paste"],
    [/sharp|blade|knife|cut|slice|chop|saw|razor|dagger|sword|machete|scissor|needle|pin /, ["knife", "scissors", "boxcutter", "huntknife"], "Looks like something sharp"],
    [/gas|fuel|petrol|diesel|flammab|burn|fire|flame|light|match|spark|explos|firework|bomb|ignit|butane|propane/, ["flammable", "lighter", "fireworks", "campstove"], "Looks flammable or explosive"],
    [/gun|weapon|pistol|rifle|bullet|ammo|shoot|arrow|bow |taser|stun|pepper|mace|baton|knuckle/, ["firearm", "ammo", "pepper", "toygun", "martial"], "Looks like a weapon"],
    [/food|eat|snack|meat|fruit|veg|plant|seed|flower|animal|pet|insect|cheese|milk|egg|fish|bread|cake|sweet|chocolate|nut|rice/, ["food", "meat", "produce", "pet"], "Looks like food, a plant or an animal"],
    [/medic|pill|tablet|drug|inject|syringe|oxygen|health|vitamin|supplement|inhaler|insulin|cream/, ["medicine", "syringe", "oxygen"], "Looks like medicine or a medical item"],
    [/baby|infant|formula|toddler|nappy|diaper/, ["babyfood", "everyday"], "Looks like a baby item"],
    [/heavy|big|large|huge|tv|screen|furniture|wheel|engine|car |bike|bicycle|tyre|tire|motor/, ["tv", "carparts", "sportsgear"], "Looks large or heavy"],
    [/sport|ball|club|racket|racquet|ski|surf|golf|cricket|hockey|gym|weights|fishing|rod|tackle/, ["sportsgear", "golf", "bat", "sticks", "fishing"], "Looks like sports gear"],
    [/music|instrument|guitar|drum|piano|violin|flute|horn|trumpet|saxophone/, ["instrument_small", "instrument_large", "doublebass"], "Looks like a musical instrument"],
    [/alcohol|wine|beer|spirit|liquor|whisk|vodka|gin |rum|brandy|champagne|cider|tequila/, ["alc24", "alc70", "alc_over70"], "Looks like alcohol"],
    [/tool|hammer|screw|drill|wrench|spanner|plier|crowbar|axe|hatchet/, ["handtools", "drill", "axe"], "Looks like a tool"],
    [/powder|dust|flour|salt|sugar|spice|protein|talc/, ["powder", "food"], "Looks like a powder"],
    [/cloth|wear|shirt|shoe|bag|gift|card|book|decor|vase|ornament|glass|ceramic|toy|pillow|towel|blanket|souvenir|jewel|watch|hat|belt|pen |paper/, ["everyday"], "Looks like an everyday personal item"],
    [/smok|vape|cigar|tobacco|hookah|shisha/, ["vape", "lighter"], "Looks like a smoking item"],
    [/scooter|hoverboard|skateboard|segway|unicycle|e-?bike/, ["hoverboard"], "Looks like a battery-powered ride-on"],
    [/wheelchair|mobility|walker|crutch/, ["mobility"], "Looks like a mobility aid"]
  ];
  function grams(s) {
    var p = "  " + s + " ", out = [], i;
    for (i = 0; i + 3 <= p.length; i++) out.push(p.substr(i, 3));
    return out;
  }
  // Which words share three-letter chunks with the query word. Built on first use.
  function gramIndex(index) {
    if (index.G) return index;
    var G = {}, T = {}, j, k, g, list, seen;
    for (j = 0; j < index.U.length; j++) {
      list = grams(index.U[j]); seen = {};
      for (k = 0; k < list.length; k++) { g = list[k]; if (!seen[g]) { seen[g] = 1; (G[g] = G[g] || []).push(j); } }
      index.U[j] = index.U[j];
    }
    for (j = 0; j < index.length; j++) {
      index[j].w.forEach(function (w) { (T[w] = T[w] || []).push(j); });
    }
    index.G = G; index.T = T;
    return index;
  }
  function similarTerms(index, nq, minSim) {
    gramIndex(index);
    var qwords = nq.split(" "), best = {}, res = [];
    qwords.forEach(function (qw) {
      if (qw.length < 3) return;
      var qg = grams(qw), qn = qg.length, count = {}, k, g, p, l, w, sim;
      for (k = 0; k < qg.length; k++) {
        p = index.G[qg[k]]; if (!p) continue;
        for (l = 0; l < p.length; l++) count[p[l]] = (count[p[l]] || 0) + 1;
      }
      for (w in count) {
        sim = (2 * count[w]) / (qn + grams(index.U[w]).length);
        if (sim < minSim) continue;
        (index.T[w] || []).forEach(function (ei) {
          var e = index[ei], sc = sim * 50, b = best[e.i];
          if (!b || sc > b.score) best[e.i] = { id: e.i, term: e.t, kind: e.k, score: sc, tier: "similar" };
        });
      }
    });
    Object.keys(best).forEach(function (k) { res.push(best[k]); });
    res.sort(function (a, b) { return b.score - a.score; });
    return res;
  }
  function closest(index, query, limit, known) {
    var nq = norm(query), lim = limit || 6, out = [], seen = {};
    if (nq.length < 2) return { tier: "none", results: [] };
    function put(r) { if (!seen[r.id] && (!known || known[r.id])) { seen[r.id] = 1; out.push(r); } }
    // 1. weak word and fuzzy matches
    search(index, query, lim, 1).forEach(function (r) { r.tier = "close"; put(r); });
    var tier = out.length ? "close" : "";
    // 2. similar spelling, matched word by word
    if (out.length < lim) {
      similarTerms(index, nq, 0.45).slice(0, lim).forEach(put);
      if (!tier && out.length) tier = "similar";
    }
    // keep only results that are close to the best one, so weak guesses do not pad the list
    var topClose = 0, topSim = 0;
    out.forEach(function (r) { if (r.tier === "close") topClose = Math.max(topClose, r.score); if (r.tier === "similar") topSim = Math.max(topSim, r.score); });
    out = out.filter(function (r) {
      if (r.tier === "close") return r.score >= Math.max(30, topClose * 0.75);
      if (r.tier === "similar") return r.score >= Math.max(30, topSim * 0.8);
      return true;
    });
    seen = {}; out.forEach(function (r) { seen[r.id] = 1; });
    // 3. what it seems to be, from keywords in the query
    var text = " " + nq + " ", hints = [];
    HINTS.forEach(function (h) {
      if (h[0].test(text)) h[1].forEach(function (id) { hints.push({ id: id, term: null, kind: "hint", score: 1, why: h[2], tier: "hint" }); });
    });
    if (hints.length) {
      if (!out.length) tier = "hint";
      hints.forEach(function (h) { if (out.length < lim) put(h); });
    }
    if (!out.length) tier = "none";
    else if (out[0].tier !== tier) tier = out[0].tier;
    return { tier: tier || "none", results: out.slice(0, lim), hints: hints.length };
  }
  var api = { norm: norm, build: build, search: search, closest: closest, HINTS: HINTS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.PackMatcher = api;
})(typeof window !== "undefined" ? window : this);
