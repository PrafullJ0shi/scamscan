/* scamscan browser engine. Mirrors src/scamscan/text.py and model.py; tests/test_parity.py
   checks that both give the same scores. Works as a browser global and as a Node module. */
(function (root) {
  "use strict";
  var URL_RE = /(https?:\/\/\S+|www\.\S+|\b[a-z0-9-]+\.(com|net|org|in|co|ly|me|info|xyz|link)\b\S*)/g;
  var MONEY_RE = /[£$€₹]|\brs\.?(?=\s?[0-9])|\binr\b/g;
  var LONGNUM_RE = /[0-9]{5,}/g;
  var NUM_RE = /[0-9]+/g;
  var TOKEN_RE = /[a-z_]+|[!?]/g;

  function normalise(text) {
    return text.toLowerCase()
      .replace(URL_RE, " xurlx ")
      .replace(MONEY_RE, " xmoneyx ")
      .replace(LONGNUM_RE, " xlongnumx ")
      .replace(NUM_RE, " xnumx ");
  }
  function tokenize(text) { return normalise(text).match(TOKEN_RE) || []; }
  function ngrams(tokens) {
    var out = tokens.slice();
    for (var i = 0; i + 1 < tokens.length; i++) out.push(tokens[i] + " " + tokens[i + 1]);
    return out;
  }
  function Checker(model) {
    this.index = new Map();
    for (var i = 0; i < model.terms.length; i++) this.index.set(model.terms[i], i);
    this.terms = model.terms; this.idf = model.idf; this.coef = model.coef;
    this.bias = model.bias; this.threshold = model.threshold || 0.5;
  }
  Checker.prototype.check = function (text, top) {
    top = top || 5;
    var counts = new Map();
    ngrams(tokenize(text)).forEach(function (g) {
      var i = this.index.get(g);
      if (i !== undefined) counts.set(i, (counts.get(i) || 0) + 1);
    }, this);
    var vec = [], norm = 0;
    counts.forEach(function (c, i) {
      var v = (1 + Math.log(c)) * this.idf[i]; vec.push([i, v]); norm += v * v;
    }, this);
    norm = Math.sqrt(norm) || 1;
    var z = this.bias, contrib = [];
    for (var k = 0; k < vec.length; k++) {
      var i = vec[k][0], c = (vec[k][1] / norm) * this.coef[i];
      z += c; contrib.push([this.terms[i], c]);
    }
    contrib.sort(function (a, b) { return Math.abs(b[1]) - Math.abs(a[1]); });
    var score = 1 / (1 + Math.exp(-z));
    return { score: score, scam: score >= this.threshold, reasons: contrib.slice(0, top) };
  };
  var api = { normalise: normalise, tokenize: tokenize, Checker: Checker };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Scamscan = api;
})(this);
