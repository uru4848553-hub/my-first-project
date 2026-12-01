// 画面づくりの小さな道具

export const $ = (s) => document.querySelector(s);

// 要素を作る。文字は必ず textContent で入れる（記録や AI の答えを HTML として扱わない）
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k === "style") el.setAttribute("style", v);
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : String(v));
  }
  for (const k of kids.flat(Infinity)) {
    if (k == null || k === false) continue;
    el.append(k instanceof Node ? k : String(k));
  }
  return el;
}

export const norm = (s) => String(s || "").normalize("NFKC").toLowerCase()
  .replace(/[\s・:：\-－―!！?？、。,.'’"“”「」『』()（）]/g, "");

export function todayStr() {
  const d = new Date();
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}
export const fmtDate = (s) => s ? String(s).slice(0, 10).replace(/-/g, ".") : "";
export const clip = (s, n) => { s = String(s || ""); return s.length > n ? s.slice(0, n) + "…" : s; };
export const fmtScore = (n) => (n == null || n === "") ? null : (Number(n) % 1 === 0 ? Number(n).toFixed(0) : Number(n).toFixed(1));

function hashHue(s) { let x = 0; for (const c of String(s)) x = (x * 31 + c.codePointAt(0)) >>> 0; return x % 360; }
export function poster(title, big) {
  const h1 = hashHue(title), h2 = (h1 + 40) % 360;
  return h("div", { class: "poster" + (big ? " big" : ""), style: `--h1:${h1};--h2:${h2}`, "aria-hidden": "true", text: clip(title, big ? 22 : 14) });
}

let toastTimer;
export function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, 3000);
}

export const SERVICES = [
  { key: "Netflix", label: "Netflix", url: (q) => "https://www.netflix.com/search?q=" + encodeURIComponent(q) },
  { key: "Prime Video", label: "Prime Video", url: (q) => "https://www.amazon.co.jp/s?k=" + encodeURIComponent(q) + "&i=instant-video" },
  { key: "U-NEXT", label: "U-NEXT", url: (q) => "https://video.unext.jp/freeword?query=" + encodeURIComponent(q) },
];
export function normService(s) {
  const t = norm(s);
  if (t.includes("netflix")) return "Netflix";
  if (t.includes("prime") || t.includes("amazon")) return "Prime Video";
  if (t.includes("unext")) return "U-NEXT";
  return null;
}
export function svcRow(title, services, checked) {
  const on = new Set((services || []).map(normService).filter(Boolean));
  const tip = checked ? "で配信あり（調べた結果）" : "で配信あり（AIの推定）";
  return h("div", { class: "svc-row" }, SERVICES.map((s) =>
    h("a", { class: "svc" + (on.has(s.key) ? " on" : ""), href: s.url(title), target: "_blank", rel: "noopener",
      title: on.has(s.key) ? s.label + tip : s.label + "で探す",
      text: s.label + (on.has(s.key) ? "" : " で探す") })));
}

// localStorage は使えないこともあるので必ず try で包む
export const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  del(k) { try { localStorage.removeItem(k); } catch (e) {} },
};
