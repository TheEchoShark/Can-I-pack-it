/* Closest-match search over the word matrix. Works in the browser and in Node. */
(function (root) {
  function norm(s) {
    return String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/['’]/g, "").replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").trim();
  }
  function lev(a, b) {
    var m = a.length, n = b.length, i, j, prev = [], cur;
    for (j = 0; j <= n; j++) prev[j] = j;
    for (i = 1; i <= m; i++) {
      cur = [i];
      for (j = 1; j <= n; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
      }
      prev = cur;
    }
    return prev[n];
  }
  function tokSim(q, t) {
    if (q === t) return 1;
    if (t.indexOf(q) === 0) return q.length >= 2 ? 0.96 : 0.5;
    if (q.length < 4) return 0;
    var s = 1 - lev(q, t) / Math.max(q.length, t.length);
    var sp = (1 - lev(q, t.slice(0, q.length)) / q.length) * 0.92;
    var best = Math.max(s, sp);
    return best >= 0.8 ? best : 0;
  }
  var KIND = { item: 0, synonym: 1, brand: 2 };
  function build(terms) {
    return terms.map(function (r) {
      var n = norm(r.t);
      return { t: r.t, i: r.i, k: r.k, n: n, w: n.split(" ") };
    });
  }
  function scoreTerm(nq, qw, e) {
    var nt = e.n;
    if (nq === nt) return 100;
    if (nt.indexOf(nq) === 0) return 90 - Math.min(8, (nt.length - nq.length) * 0.3);
    if (nt.length >= 2 && (" " + nq + " ").indexOf(" " + nt + " ") > -1) return 88 - Math.min(8, (nq.length - nt.length) * 0.2);
    var sum = 0, hit = 0, k, j, best, s;
    for (k = 0; k < qw.length; k++) {
      best = 0;
      for (j = 0; j < e.w.length; j++) { s = tokSim(qw[k], e.w[j]); if (s > best) best = s; }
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
  function search(index, query, limit, threshold) {
    var nq = norm(query);
    if (nq.length < 2) return [];
    var qw = nq.split(" "), bestById = {}, n, e, s, b;
    for (n = 0; n < index.length; n++) {
      e = index[n];
      s = scoreTerm(nq, qw, e);
      if (s <= 0) continue;
      b = bestById[e.i];
      if (!b || s > b.score || (s === b.score && KIND[e.k] < KIND[b.kind])) bestById[e.i] = { id: e.i, term: e.t, kind: e.k, score: s };
    }
    var out = Object.keys(bestById).map(function (k) { return bestById[k]; })
      .filter(function (r) { return r.score >= (threshold == null ? 45 : threshold); });
    out.sort(function (a, b) { return b.score - a.score || KIND[a.kind] - KIND[b.kind] || a.term.length - b.term.length; });
    return out.slice(0, limit || 8);
  }
  var api = { norm: norm, build: build, search: search };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.PackMatcher = api;
})(typeof window !== "undefined" ? window : this);
