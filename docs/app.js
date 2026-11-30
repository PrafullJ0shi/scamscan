(function () {
  "use strict";
  var LABELS = { xurlx: "[a link]", xmoneyx: "[money sign]", xlongnumx: "[long number]", xnumx: "[number]" };
  function pretty(term) {
    return term.split(" ").map(function (w) { return LABELS[w] || w; }).join(" ");
  }
  var checker = null;
  var msg = document.getElementById("msg");
  function render() {
    if (!checker || !msg.value.trim()) return;
    var r = checker.check(msg.value, 5);
    var out = document.getElementById("out");
    var v = document.getElementById("verdict");
    v.textContent = r.scam ? "Reads like a scam" : "Reads like an ordinary message";
    v.parentNode.className = "verdict" + (r.scam ? " scam" : "");
    document.getElementById("score").textContent = "scam score " + Math.round(r.score * 100) + "%";
    var ul = document.getElementById("reasons");
    ul.innerHTML = "";
    if (!r.reasons.length) {
      var li0 = document.createElement("li");
      li0.textContent = "No words the model knows. The score is a guess.";
      ul.appendChild(li0);
    }
    r.reasons.forEach(function (p) {
      var li = document.createElement("li");
      var s = document.createElement("span");
      s.textContent = pretty(p[0]);
      if (p[1] > 0) s.className = "up";
      li.appendChild(s);
      li.appendChild(document.createTextNode(p[1] > 0 ? " pushes towards scam" : " pushes towards ordinary"));
      ul.appendChild(li);
    });
    out.hidden = false;
  }
  document.getElementById("go").addEventListener("click", render);
  Array.prototype.forEach.call(document.querySelectorAll(".chip"), function (b) {
    b.addEventListener("click", function () { msg.value = b.getAttribute("data-t"); render(); });
  });
  fetch("model.json").then(function (r) { return r.json(); }).then(function (m) {
    checker = new Scamscan.Checker(m);
    render();
  });
  fetch("metrics.json").then(function (r) { return r.json(); }).then(function (m) {
    var ham = m.confusion.tn + m.confusion.fp;
    var set = function (k, v) { var e = document.querySelector('[data-m="' + k + '"]'); if (e) e.textContent = v; };
    set("recall", (m.recall * 100).toFixed(1) + "%");
    set("fp", String(m.confusion.fp));
    set("ham", ham.toLocaleString("en"));
  });
})();
