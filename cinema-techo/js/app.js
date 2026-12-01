import { $, h, norm, todayStr, fmtDate, clip, fmtScore, poster, toast, SERVICES, normService, svcRow, store } from "./util.js";
import { db, isDemo, isConfigured, dbErrorText } from "./db.js";
import { askJson, askText, checkStreaming, aiErrorText, hasKey, getKey, setKey, testKey, monthCost, SEARCH_SCHEMA, REC_SCHEMA } from "./ai.js";
import { OWNER_NAME } from "../config.js";

// ============================================================
// 状態
// ============================================================
const S = {
  movies: [], result: null, loaded: false, name: OWNER_NAME || "ヒロキ",
  view: ["watched", "want", "recs"].includes(store.get("cinema.view", "")) ? store.get("cinema.view", "") : "watched",
  moods: new Set(), time: "指定なし", ctl: null, busy: false,
};
const MOODS = ["泣ける", "笑える", "ハラハラ", "頭を使う", "スカッと", "しっとり", "怖い", "ぼーっと見たい", "誰かと見る"];
const TIMES = ["指定なし", "90分以内", "2時間以内", "2時間半以内"];

const byId = (id) => S.movies.find((m) => m.id === id);
function findMovie(title, year) {
  const t = norm(title);
  if (!t) return null;
  return S.movies.find((m) => (norm(m.title) === t || (m.original_title && norm(m.original_title) === t)) &&
    (!year || !m.year || Number(m.year) === Number(year)));
}

// ============================================================
// 保存（Supabase / お試しモード）
// ============================================================
async function addMovies(rows) {
  try {
    const made = await db.insertMovies(rows);
    S.movies.push(...made); render(); return made;
  } catch (e) { toast(dbErrorText(e)); return null; }
}
async function updateMovie(id, patch) {
  try {
    const row = await db.updateMovie(id, patch);
    const i = S.movies.findIndex((m) => m.id === id);
    if (i >= 0) S.movies[i] = row;
    render(); return row;
  } catch (e) { toast(dbErrorText(e)); return null; }
}
async function removeMovie(id) {
  try { await db.deleteMovie(id); S.movies = S.movies.filter((m) => m.id !== id); render(); return true; }
  catch (e) { toast(dbErrorText(e)); return false; }
}
async function reloadMovies() {
  try { S.movies = await db.listMovies(); S.loaded = true; render(); }
  catch (e) { S.loaded = true; setBanner(dbErrorText(e)); render(); }
}

// ============================================================
// 画面：ヘッダー
// ============================================================
function setBanner(text) { const b = $("#banner"); if (text) { b.textContent = text; b.hidden = false; } else b.hidden = true; }

function renderGreet() {
  $("#ownerName").textContent = S.name + "の";
  const roman = { "ヒロキ": "HIROKI" }[S.name];
  $("#eyebrow").textContent = (roman ? roman + "'S " : "MY ") + "CINEMA NOTE";
  document.title = S.name + "のシネマ手帳";
  const hr = new Date().getHours();
  const hello = hr >= 5 && hr < 11 ? "おはようございます" : hr >= 11 && hr < 17 ? "こんにちは" : "こんばんは";
  const w = S.movies.filter((m) => m.status === "watched" && m.watched_on).sort((a, b) => String(b.watched_on).localeCompare(String(a.watched_on)));
  let tail = "";
  if (S.loaded && !w.length) tail = "最初の1本を記録しましょう。";
  else if (w.length) {
    const days = Math.round((new Date(todayStr()) - new Date(String(w[0].watched_on).slice(0, 10))) / 86400000);
    tail = `最後に見たのは「${clip(w[0].title, 18)}」、${days <= 0 ? "今日" : days === 1 ? "昨日" : days + "日前"}です。`;
    if (days >= 14) tail += "そろそろ1本どうですか。";
  }
  $("#greet").textContent = `${S.name}さん、${hello}。${tail}`;
}

function renderStats() {
  const w = S.movies.filter((m) => m.status === "watched");
  const scored = w.filter((m) => m.score != null);
  const avg = scored.length ? (scored.reduce((a, m) => a + Number(m.score), 0) / scored.length).toFixed(1) : "—";
  const y = String(new Date().getFullYear());
  const thisYear = w.filter((m) => String(m.watched_on || "").startsWith(y)).length;
  const want = S.movies.filter((m) => m.status === "want").length;
  $("#stats").replaceChildren(
    h("span", null, h("b", { text: w.length }), "本 見た"),
    h("span", null, h("b", { text: thisYear }), `本 ${y}年`),
    h("span", null, "平均 ", h("b", { text: avg }), "点"),
    h("span", null, h("b", { text: want }), "本 見たい"));
}

// ============================================================
// 画面：見た・見たい
// ============================================================
function matchesQuery(m, q) {
  if (!q) return true;
  const t = norm(q);
  return [m.title, m.original_title, m.director, m.comment, (m.genres || []).join(" ")].some((x) => norm(x).includes(t));
}

function watchedCard(m, no) {
  const sc = fmtScore(m.score);
  return h("button", { class: "ticket", onclick: () => openEditor(m) },
    poster(m.title),
    h("div", { class: "t-body" },
      h("h3", { text: m.title }),
      h("p", { class: "meta", text: [m.year, m.director].filter(Boolean).join(" · ") || "作品情報なし" }),
      m.comment ? h("p", { class: "comment", text: m.comment }) : null),
    h("div", { class: "t-stub" },
      no ? h("span", { class: "t-no num", text: "No." + String(no).padStart(3, "0") }) : null,
      sc ? h("span", { class: "score num" }, sc, h("small", { text: "/10" })) : h("span", { class: "score none", text: "未採点" }),
      h("span", { class: "t-date num", text: fmtDate(m.watched_on) })));
}

function ticketNumbers() {
  const all = S.movies.filter((m) => m.status === "watched")
    .sort((a, b) => String(a.watched_on || "9999").localeCompare(String(b.watched_on || "9999")) || String(a.created_at).localeCompare(String(b.created_at)));
  return new Map(all.map((m, i) => [m.id, i + 1]));
}

function memoryCard() {
  const t = todayStr(), md = t.slice(5), y = Number(t.slice(0, 4));
  const hits = S.movies.filter((m) => m.status === "watched" && m.watched_on && String(m.watched_on).slice(5, 10) === md && Number(String(m.watched_on).slice(0, 4)) < y);
  if (!hits.length) return null;
  const m = hits.sort((a, b) => String(b.watched_on).localeCompare(String(a.watched_on)))[0];
  const ago = y - Number(String(m.watched_on).slice(0, 4));
  return h("button", { class: "memory", onclick: () => openEditor(m) },
    h("span", { class: "lbl", text: ago + "年前の今日" }),
    h("span", { text: `「${m.title}」を見ていました${m.score != null ? "（" + fmtScore(m.score) + "点）" : ""}。` }),
    m.comment ? h("span", { class: "meta", text: "そのときの感想：" + clip(m.comment, 60) }) : null);
}

function checkedLine(m) {
  if (!m.services_checked_at) return null;
  const d = new Date(m.services_checked_at);
  return h("p", { class: "svc-checked", text: `配信は ${d.getMonth() + 1}/${d.getDate()} に調べた結果${m.services_note ? "：" + m.services_note : ""}` });
}

function wantCard(m) {
  return h("div", { class: "ticket no-stub" },
    poster(m.title),
    h("div", { class: "t-body" },
      h("h3", { text: m.title }),
      h("p", { class: "meta", text: [m.year, m.director, m.runtime ? m.runtime + "分" : null].filter(Boolean).join(" · ") || "作品情報なし" }),
      m.comment ? h("p", { class: "comment", text: m.comment }) : null,
      svcRow(m.title, m.services, !!m.services_checked_at),
      checkedLine(m),
      h("div", { class: "row-actions" },
        h("button", { class: "btn primary small", onclick: () => openEditor(m, { status: "watched" }), text: "見た！点数をつける" }),
        h("button", { class: "btn small", onclick: () => openEditor(m), text: "編集" }))));
}

function emptyState(kind) {
  if (!S.loaded) return h("div", { class: "empty" }, h("div", { class: "status-line" }, h("span", { class: "spinner" }), "記録を読み込んでいます…"));
  if (kind === "watched") {
    const sample = h("div", { class: "ticket", "aria-hidden": "true" },
      poster("見本の映画"),
      h("div", { class: "t-body" }, h("h3", { text: "（見本）ここに映画が並びます" }),
        h("p", { class: "meta", text: "公開年 · 監督" }), h("p", { class: "comment", text: "見た日・点数・コメントが半券のように残ります。" })),
      h("div", { class: "t-stub" }, h("span", { class: "t-no", text: "No.001" }), h("span", { class: "score num" }, "8.5", h("small", { text: "/10" })), h("span", { class: "t-date", text: "見た日" })));
    return h("div", { class: "empty" },
      h("span", { class: "sample-tag", text: "まだ記録がありません" }), sample,
      h("p", { text: "下の「＋」から、見た映画を記録しましょう。タイトルを入れて「AIで探す」を押すと、公開年や監督が自動で入ります。Netflix の視聴履歴は右上のメニューから取り込めます。" }),
      h("button", { class: "btn primary", onclick: () => openEditor(null, { status: "watched" }), text: "最初の1本を記録する" }));
  }
  return h("div", { class: "empty" },
    h("p", { text: "見たい映画はまだありません。「＋」で「見たい」を選んで追加するか、「AI」タブのおすすめから追加しましょう。" }),
    h("div", { class: "row-actions" },
      h("button", { class: "btn primary small", onclick: () => openEditor(null, { status: "want" }), text: "見たい映画を追加" }),
      h("button", { class: "btn small", onclick: () => setView("recs"), text: "AIにおすすめを聞く" })));
}

function renderWatched() {
  const q = $("#qWatched").value.trim();
  const sort = $("#sortWatched").value;
  const list = S.movies.filter((m) => m.status === "watched" && matchesQuery(m, q));
  list.sort((a, b) => {
    if (sort === "score") return (b.score ?? -1) - (a.score ?? -1) || String(b.watched_on || "").localeCompare(String(a.watched_on || ""));
    if (sort === "title") return String(a.title).localeCompare(String(b.title), "ja");
    return String(b.watched_on || "").localeCompare(String(a.watched_on || "")) || String(b.created_at).localeCompare(String(a.created_at));
  });
  const box = $("#listWatched");
  if (!S.movies.some((m) => m.status === "watched")) return box.replaceChildren(emptyState("watched"));
  if (!list.length) return box.replaceChildren(h("p", { class: "note", text: "見つかりませんでした。" }));
  const nos = ticketNumbers();
  const mem = q ? null : memoryCard();
  box.replaceChildren(...(mem ? [mem] : []), ...list.map((m) => watchedCard(m, nos.get(m.id))));
}

function renderWant() {
  const q = $("#qWant").value.trim();
  const list = S.movies.filter((m) => m.status === "want" && matchesQuery(m, q)).sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
  const box = $("#listWant");
  if (!S.movies.some((m) => m.status === "want")) return box.replaceChildren(emptyState("want"));
  if (!list.length) return box.replaceChildren(h("p", { class: "note", text: "見つかりませんでした。" }));
  box.replaceChildren(...list.map(wantCard));
}

// ============================================================
// 画面：AI
// ============================================================
const COMMANDS = [
  { id: "tonight", name: "今夜の1本", desc: "見たいリストから、気分と時間に合う1本を選ぶ" },
  { id: "six", name: "おすすめ6本", desc: "記録から好みを読んで、まだ見ていない映画を6本" },
  { id: "hidden", name: "見落とし名作", desc: "評価の高い名作のうち、まだ見ていない合いそうなもの" },
  { id: "similar", name: "似ている映画", desc: "好きな1本を選んで、似た映画を探す" },
  { id: "rewatch", name: "もう一度見る", desc: "見た映画から、今また見ると刺さりそうな作品" },
  { id: "gacha", name: "見たいガチャ", desc: "見たいリストから運まかせで1本（AIなし・すぐ出る）" },
  { id: "profile", name: "好み診断", desc: "点数とコメントから、映画の好みを分析" },
  { id: "year", name: "今年の振り返り", desc: "今年見た映画のベスト3と傾向" },
];

function fromAi(r, status) {
  return {
    title: String(r.title || "").slice(0, 200), original_title: String(r.original_title || "").slice(0, 200),
    year: Number(r.year) || null, director: String(r.director || "").slice(0, 120),
    genres: Array.isArray(r.genres) ? r.genres.map(String).slice(0, 6) : [], runtime: Number(r.runtime) || null,
    synopsis: String(r.synopsis || "").slice(0, 400),
    services: Array.isArray(r.services) ? [...new Set(r.services.map(normService).filter(Boolean))] : [],
    status, score: null, comment: "", watched_on: status === "watched" ? todayStr() : null,
  };
}

function recCard(r, opts = {}) {
  const existing = findMovie(r.title, r.year) || (r.original_title ? findMovie(r.original_title, r.year) : null);
  let actions;
  if (existing && existing.status === "want") {
    actions = [h("button", { class: "btn primary small", onclick: () => openEditor(existing, { status: "watched" }), text: "見た！点数をつける" })];
  } else if (existing) {
    actions = [h("button", { class: "btn small", onclick: () => openEditor(existing), text: "記録を開く" })];
  } else {
    const addBtn = h("button", { class: "btn primary small", text: "見たいに追加" });
    addBtn.addEventListener("click", async () => {
      addBtn.disabled = true;
      const ok = await addMovies([fromAi(r, "want")]);
      if (ok) toast("「" + r.title + "」を見たいに追加しました"); else addBtn.disabled = false;
    });
    actions = [addBtn, h("button", { class: "btn small", onclick: () => openEditor(null, fromAi(r, "watched")), text: "もう見た" })];
  }
  const shown = existing ? { ...r, year: r.year || existing.year, director: r.director || existing.director, runtime: r.runtime || existing.runtime,
    services: existing.services_checked_at ? existing.services : ((r.services && r.services.length) ? r.services : existing.services) } : r;
  return h("div", { class: "rec" + (opts.pick ? " pick" : "") },
    poster(shown.title, true),
    h("div", { class: "body" },
      opts.tag ? h("span", { class: "pick-tag", text: opts.tag }) : null,
      h("h3", { text: shown.title }),
      h("p", { class: "meta", text: [shown.year, shown.director, shown.runtime ? shown.runtime + "分" : null].filter(Boolean).join(" · ") }),
      (shown.genres && shown.genres.length) ? h("div", { class: "chips" }, shown.genres.slice(0, 4).map((g) => h("span", { class: "chip", text: g }))) : null,
      typeof shown.match === "number" ? h("span", { class: "match num", text: "相性 " + Math.round(shown.match) + "%" }) : null,
      shown.reason ? h("p", { class: "reason", text: shown.reason }) : null,
      shown.synopsis ? h("p", { class: "synopsis", text: shown.synopsis }) : null,
      svcRow(shown.title, shown.services, !!(existing && existing.services_checked_at)),
      existing ? checkedLine(existing) : null,
      h("div", { class: "row-actions" }, actions)));
}

function renderRecs() {
  const mb = $("#moods");
  if (!mb.childElementCount) MOODS.forEach((m) => {
    const b = h("button", { class: "mood", "aria-pressed": "false", text: m });
    b.addEventListener("click", () => { S.moods.has(m) ? S.moods.delete(m) : S.moods.add(m); b.setAttribute("aria-pressed", S.moods.has(m)); });
    mb.append(b);
  });
  const tb = $("#times");
  if (!tb.childElementCount) TIMES.forEach((t) => {
    const b = h("button", { class: "mood", "aria-pressed": String(S.time === t), text: t });
    b.addEventListener("click", () => { S.time = t; tb.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", x.textContent === t)); });
    tb.append(b);
  });
  $("#keyNotice").replaceChildren(hasKey() ? "" : h("div", { class: "banner" },
    h("p", { style: "margin:0 0 8px", text: "AI を使うには Claude の API キーが必要です（最初に1回だけ入れます）。「見たいガチャ」はキーなしで使えます。" }),
    h("button", { class: "btn primary small", onclick: () => openMenu("key"), text: "API キーを入れる" })));
  $("#cmds").replaceChildren(...COMMANDS.map((c) =>
    h("button", { class: "cmd", disabled: S.busy || (c.id !== "gacha" && !hasKey()), onclick: () => runCommand(c.id) },
      h("b", { text: c.name }), h("span", { text: c.desc }))));
  $("#btnAsk").disabled = S.busy || !hasKey();
  renderResult();
}

function renderResult() {
  const box = $("#resultBox");
  const r = S.result;
  if (!r) {
    const watched = S.movies.filter((m) => m.status === "watched").length;
    box.replaceChildren(h("div", { class: "empty" }, h("p", { text: watched < 3
      ? `${S.name}さんの記録がまだ少ないので、まずは見た映画を3本以上、点数とコメント付きで入れるのがおすすめです。今の記録でもコマンドは試せます。`
      : "上のコマンドを押すと、ここに結果が出ます。" })));
    return;
  }
  if (r.kind === "similar-pick") {
    const watched = S.movies.filter((m) => m.status === "watched").sort((a, b) => (b.score ?? -1) - (a.score ?? -1));
    if (!watched.length) { box.replaceChildren(h("p", { class: "note", text: "見た映画を1本以上記録すると使えます。" })); return; }
    const sel = h("select", { id: "similarSel", "aria-label": "もとにする映画" }, watched.map((m) => h("option", { value: m.id, text: m.title + (m.score != null ? `（${fmtScore(m.score)}点）` : "") })));
    box.replaceChildren(h("div", { class: "ask" },
      h("label", { class: "lbl", for: "similarSel", text: "どの映画に似たものを探しますか" }), sel,
      h("button", { class: "btn primary block", disabled: S.busy, text: "似ている映画を探す",
        onclick: () => { const m = byId(sel.value); if (m) runCommand("similar-go", { movie: m }); } })));
    return;
  }
  const when = r.created_at ? new Date(r.created_at) : null;
  const stamp = when ? `${when.getMonth() + 1}/${when.getDate()} ${String(when.getHours()).padStart(2, "0")}:${String(when.getMinutes()).padStart(2, "0")}` : "";
  const out = [h("div", { class: "result-head" }, h("h2", { text: r.heading || "おすすめ" }), h("span", { class: "note num", text: stamp }))];
  if (r.mood) out.push(h("p", { class: "note", text: "条件：" + r.mood }));
  if (r.text != null && !(r.recs && r.recs.length)) {
    out.push(h("div", { class: "answer" },
      r.question ? h("p", { class: "q", text: "Q. " + r.question }) : null,
      h("p", { class: "a", id: "answerText", text: r.text || "考えています…" })));
  } else {
    if (r.summary) out.push(h("div", { class: "taste" }, h("h3", { text: r.kind === "similar" ? "もとにした映画について" : r.kind === "tonight" ? "選んだ決め手" : `${S.name}さんの好み（AIの分析）` }), h("p", { text: r.summary })));
    (Array.isArray(r.recs) ? r.recs : []).forEach((x, i) => {
      const pick = (r.kind === "tonight" || r.kind === "gacha") && i === 0;
      const tag = pick ? (r.kind === "gacha" ? "今日はこれ" : "今夜はこれ") : (r.kind === "tonight" ? "ほかの候補" : null);
      out.push(recCard(x, { pick, tag }));
    });
    if (r.kind !== "gacha" && r.kind !== "rewatch") out.push(h("p", { class: "note", text: "配信の表示は AI の推定です。「見たい」に追加してから「編集」→「配信を今調べる」で、ウェブ検索した最新の情報に更新できます。" }));
    if (r.kind === "gacha") out.push(h("button", { class: "btn block", text: "もう1回まわす", onclick: () => runCommand("gacha") }));
  }
  box.replaceChildren(...out);
}

// ---- AI に渡す記録 ----
function recordLines(list) {
  return list.map((m) => `- ${m.title}${m.year ? "（" + m.year + "）" : ""}｜${m.score != null ? m.score + "点" : "未採点"}${m.watched_on ? "｜" + String(m.watched_on).slice(0, 10) : ""}${m.comment ? "｜" + clip(m.comment.replace(/\s+/g, " "), 150) : ""}`).join("\n");
}
function recordBlock() {
  const watched = S.movies.filter((m) => m.status === "watched")
    .sort((a, b) => String(b.watched_on || "").localeCompare(String(a.watched_on || ""))).slice(0, 400);
  const want = S.movies.filter((m) => m.status === "want").slice(0, 200);
  return [
    `## ${S.name}さんが見た映画（新しい順。点数は10点満点）`,
    watched.length ? recordLines(watched) : "（まだ記録がありません）",
    "",
    `## ${S.name}さんの見たいリスト`,
    want.length ? want.map((m) => `- ${m.title}${m.year ? "（" + m.year + "）" : ""}${m.runtime ? "｜" + m.runtime + "分" : ""}${m.comment ? "｜メモ：" + clip(m.comment, 60) : ""}`).join("\n") : "（なし）",
  ].join("\n");
}
function conditionText() {
  const extra = $("#recExtra").value.trim();
  return [S.moods.size ? "気分：" + [...S.moods].join("・") : null, S.time !== "指定なし" ? "時間：" + S.time : null, extra ? "希望：" + extra : null].filter(Boolean).join("／");
}
function rules() {
  return [
    "- 実在する映画だけ。タイトルは日本での公開タイトル。",
    `- reason は、${S.name}さんの記録のどの作品・感想に基づくかを具体的に書く（80字以内）。呼びかけるときは「${S.name}さん」。`,
    "- services は日本の Netflix・Prime Video（見放題）・U-NEXT（見放題）のうち、配信されている可能性が高いものだけ。分からなければ空配列。",
    "- match は合う度合い（0〜100）。year と runtime は分からなければ 0。",
  ].join("\n");
}

function buildSpec(kind, opts) {
  const NAME = S.name;
  const cond = conditionText();
  const known = S.movies.map((m) => m.title).join("、") || "（なし）";
  const head = `あなたは${NAME}さん専属の映画コンシェルジュです。${NAME}さんの記録を読んで答えます。\n\n${recordBlock()}\n`;
  const want = S.movies.filter((m) => m.status === "want");
  const watched = S.movies.filter((m) => m.status === "watched");
  if (kind === "six" || kind === "hidden") {
    return { mode: "json", heading: kind === "six" ? "おすすめ6本" : "見落とし名作", mood: cond,
      prompt: head + `\n## 今日の条件\n${cond || "（特になし）"}\n\n## お願い\n` +
        (kind === "six"
          ? `${NAME}さんの好みを分析し、まだ見ていない映画を6本すすめてください。定番だけでなく、少し意外だが好みに合いそうな作品も1〜2本混ぜてください。点数の高い作品と感想を重視し、低い点の作品に似たものは避けてください。`
          : `映画史で評価が高く「見ておくべき」とされる名作のうち、${NAME}さんがまだ見ていなくて、好みに合いそうなものを6本選んでください。なぜ名作とされるのかも reason に短く入れてください。`) +
        `\n\n## 守ること\n- 次の作品はすすめない：${known}\n${rules()}\n- summary は${NAME}さんの好みの分析（120字以内、二人称）。` };
  }
  if (kind === "tonight") {
    if (!want.length) { toast("見たいリストが空です。先に「おすすめ6本」などで追加してください"); return null; }
    return { mode: "json", heading: "今夜の1本", mood: cond,
      prompt: head + `\n## 今夜の条件\n${cond || "（特になし）"}\n\n## お願い\n${NAME}さんの「見たいリスト」の中から、今夜の条件と好みにいちばん合う1本と、ほかの候補を最大2本選んでください。見たいリストにない作品は選ばないでください。上映時間の条件があれば必ず守ってください。recs の1件目が今夜の1本です。\n\n## 守ること\n- title は見たいリストの表記をそのまま使う。\n${rules()}\n- summary は今夜これを選んだ決め手（80字以内）。` };
  }
  if (kind === "similar") {
    const m = opts.movie;
    return { mode: "json", heading: `「${clip(m.title, 16)}」に似ている映画`, mood: "",
      prompt: head + `\n## もとにする映画\n${m.title}${m.year ? "（" + m.year + "）" : ""}｜${m.score != null ? m.score + "点" : "未採点"}｜${m.comment || "感想なし"}\n\n## お願い\nこの映画の何が${NAME}さんに刺さったのかを感想から読み取り、その要素が似ている、まだ見ていない映画を6本選んでください。reason には何が似ているかを書いてください。\n\n## 守ること\n- 次の作品はすすめない：${known}\n${rules()}\n- summary はこの映画の何が好きだったと思うか（100字以内）。` };
  }
  if (kind === "rewatch") {
    if (!watched.length) { toast("見た映画を記録すると使えます"); return null; }
    return { mode: "json", heading: "もう一度見る", mood: cond,
      prompt: head + `\n## 条件\n${cond || "（特になし）"}\n\n## お願い\n${NAME}さんが「見た映画」の中から、今もう一度見ると新しい発見がありそうな作品を3本選んでください。見てから時間がたっている作品、点数が高い作品を優先し、なぜ今見直すと良いかを reason に書いてください。見た映画にない作品は選ばないでください。\n\n## 守ること\n- title は見た映画の表記をそのまま使う。\n${rules()}\n- summary は空文字でよい。` };
  }
  if (kind === "profile") {
    if (!watched.length) { toast("見た映画を記録すると使えます"); return null; }
    return { mode: "text", heading: "好み診断",
      prompt: head + `\n## お願い\n${NAME}さんの映画の好みを診断してください。次の見出しで、合わせて600字ほど。見出しは【】で囲み、# や * などの記号は使わないでください。\n【ひとことで言うと】\n【好きな傾向】（ジャンル・監督・テーマ・雰囲気）\n【合わない傾向】\n【点数のつけ方のクセ】\n【意外な共通点】\n【次に挑戦すると良い1本】（まだ見ていない作品）\n記録が少ない場合は、そう断ったうえで分かる範囲で答えてください。` };
  }
  if (kind === "year") {
    const y = String(new Date().getFullYear());
    const yl = watched.filter((m) => String(m.watched_on || "").startsWith(y));
    if (!yl.length) { toast(`${y}年に見た映画の記録がまだありません`); return null; }
    return { mode: "text", heading: `${y}年の振り返り`,
      prompt: `あなたは${NAME}さん専属の映画コンシェルジュです。\n\n## ${NAME}さんが${y}年に見た映画（${yl.length}本）\n${recordLines(yl)}\n\n## お願い\n${y}年の映画生活を振り返ってください。次の見出しで、合わせて500字ほど。見出しは【】で囲み、# や * などの記号は使わないでください。\n【${y}年のベスト3】（点数と感想から。理由つき）\n【今年の傾向】\n【いちばん意外だった1本】\n【来年に向けて】（どんな映画に手を伸ばすと良いか）` };
  }
  if (kind === "ask") {
    return { mode: "text", heading: "AIに聞く", question: opts.q,
      prompt: head + `\n## ${NAME}さんからの質問\n${opts.q}\n\n## 答え方\n- 記録をもとに、具体的な作品名を挙げて答える。記録から分からないことは「記録からは分からない」と言い、一般的な知識で答える場合はそう断る。\n- 400字以内。# や * などの記号は使わない。\n- 映画をすすめるときは、見た映画と見たいリストにある作品は避ける（質問がそれらについてなら別）。` };
  }
  return null;
}

function cleanRecs(list) {
  return (Array.isArray(list) ? list : []).filter((r) => r && r.title).slice(0, 8).map((r) => ({
    title: String(r.title).slice(0, 200), original_title: String(r.original_title || "").slice(0, 200), year: Number(r.year) || null,
    director: String(r.director || "").slice(0, 120), genres: Array.isArray(r.genres) ? r.genres.map(String).slice(0, 6) : [],
    runtime: Number(r.runtime) || null, synopsis: String(r.synopsis || "").slice(0, 400), reason: String(r.reason || "").slice(0, 300),
    match: Number.isFinite(Number(r.match)) ? Number(r.match) : null,
    services: Array.isArray(r.services) ? [...new Set(r.services.map(normService).filter(Boolean))] : [],
  }));
}

async function saveResult(r) {
  try { await db.setState({ last_result: r }); } catch (e) { /* 結果の保存に失敗しても画面には出ている */ }
}

async function runCommand(kind, opts = {}) {
  if (S.busy) return;
  const scrollToResult = () => $("#resultBox").scrollIntoView({ behavior: "smooth", block: "start" });
  if (kind === "gacha") {
    const want = S.movies.filter((m) => m.status === "want");
    if (!want.length) { toast("見たいリストが空です"); return; }
    const prev = S.result && S.result.kind === "gacha" && S.result.recs && S.result.recs[0] ? S.result.recs[0].title : null;
    const pool = want.length > 1 ? want.filter((m) => m.title !== prev) : want;
    const m = pool[Math.floor(Math.random() * pool.length)];
    S.result = { kind: "gacha", heading: "見たいガチャ", created_at: new Date().toISOString(),
      recs: [{ title: m.title, original_title: m.original_title, year: m.year, director: m.director, genres: m.genres || [], runtime: m.runtime,
        synopsis: m.synopsis || "", reason: m.comment ? "見たい理由：" + m.comment : "", match: null, services: m.services || [] }] };
    renderRecs(); scrollToResult();
    return;
  }
  if (kind === "similar") { S.result = { kind: "similar-pick" }; renderRecs(); scrollToResult(); return; }
  if (!hasKey()) { openMenu("key"); return; }
  const realKind = kind === "similar-go" ? "similar" : kind;
  const spec = buildSpec(realKind, opts);
  if (!spec) return;
  S.busy = true; S.ctl = new AbortController();
  const signal = S.ctl.signal;
  const st = $("#recStatus");
  st.replaceChildren(h("span", { class: "spinner" }),
    h("span", { text: spec.mode === "text" ? "考えています（20秒〜1分ほど）" : `${S.name}さんの記録を読んで選んでいます（30秒〜1分ほど）` }),
    h("button", { class: "btn ghost small", text: "やめる", onclick: () => S.ctl && S.ctl.abort() }));
  st.hidden = false;
  const prev = S.result;
  let saved = null;
  try {
    if (spec.mode === "text") {
      S.result = { kind: realKind, heading: spec.heading, question: spec.question || "", text: "", created_at: new Date().toISOString() };
      renderRecs(); st.scrollIntoView({ behavior: "smooth", block: "start" });
      const text = await askText(spec.prompt, { signal, onText: (t) => { const a = document.getElementById("answerText"); if (a) a.textContent = t; S.result.text = t; } });
      S.result.text = text; saved = S.result;
    } else {
      renderRecs(); st.scrollIntoView({ behavior: "smooth", block: "start" });
      const res = await askJson(spec.prompt, REC_SCHEMA, { signal });
      const recs = cleanRecs(res && res.recs);
      if (!recs.length) throw { code: "bad_json" };
      S.result = { kind: realKind, heading: spec.heading, summary: String((res && res.summary) || "").slice(0, 600), recs, mood: spec.mood || "", created_at: new Date().toISOString() };
      saved = S.result;
    }
  } catch (e) {
    const t = aiErrorText(e); if (t) toast(t);
    if (spec.mode === "text" && e && e.partial) S.result.text = e.partial + "\n（途中で止まりました）";
    else if (spec.mode === "text") S.result = prev;
  } finally {
    S.busy = false; st.hidden = true; renderRecs();
  }
  if (saved) saveResult(saved);
}

async function askAi() {
  const q = $("#askBox").value.trim();
  if (!q) { $("#askBox").focus(); return; }
  await runCommand("ask", { q });
}

// ============================================================
// 全体の描画と画面切り替え
// ============================================================
function render() {
  renderGreet();
  renderStats();
  for (const v of ["watched", "want", "recs"]) $("#view-" + v).hidden = S.view !== v;
  document.querySelectorAll(".tab[data-view]").forEach((t) => t.setAttribute("aria-current", t.dataset.view === S.view ? "page" : "false"));
  if (S.view === "watched") renderWatched();
  if (S.view === "want") renderWant();
  if (S.view === "recs") renderRecs();
}
function setView(v) { S.view = v; store.set("cinema.view", v); render(); window.scrollTo(0, 0); }

// ============================================================
// 下から出るシート
// ============================================================
let sheetCleanup = null;
function openSheet(title, body) {
  $("#sheetTitle").textContent = title;
  $("#sheetBody").replaceChildren(body);
  $("#sheet").hidden = false;
  document.body.style.overflow = "hidden";
}
function closeSheet() {
  $("#sheet").hidden = true; document.body.style.overflow = "";
  if (sheetCleanup) { sheetCleanup(); sheetCleanup = null; }
}
document.querySelectorAll("[data-close]").forEach((el) => el.addEventListener("click", closeSheet));
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("#sheet").hidden) closeSheet(); });

// ============================================================
// 記録の入力・編集
// ============================================================
function openEditor(movie, preset) {
  const m = { title: "", original_title: "", year: null, director: "", genres: [], runtime: null, synopsis: "", services: [], status: "watched", score: null, comment: "", watched_on: null, ...(movie || {}), ...(preset || {}) };
  const isNew = !movie;
  const markingWatched = !!(movie && movie.status === "want" && preset && preset.status === "watched");
  let status = m.status;
  let noScore = !!movie && movie.status === "watched" && movie.score == null;
  let scoreVal = m.score != null ? Number(m.score) : 7;
  let dupConfirmed = false;
  let checked = movie && movie.services_checked_at ? { at: movie.services_checked_at, note: movie.services_note || "" } : null;

  const fTitle = h("input", { id: "f_title", class: "field", type: "text", value: m.title, placeholder: "映画のタイトル", autocomplete: "off" });
  const fYear = h("input", { id: "f_year", class: "field num", type: "number", inputmode: "numeric", value: m.year || "", placeholder: "公開年" });
  const fRuntime = h("input", { id: "f_runtime", class: "field num", type: "number", inputmode: "numeric", value: m.runtime || "", placeholder: "上映時間（分）" });
  const fDirector = h("input", { id: "f_director", class: "field", type: "text", value: m.director || "", placeholder: "監督" });
  const fGenres = h("input", { id: "f_genres", class: "field", type: "text", value: (m.genres || []).join("、"), placeholder: "ジャンル（、で区切る）" });
  const fSyn = h("textarea", { id: "f_synopsis", placeholder: "あらすじ" }); fSyn.value = m.synopsis || "";
  const fComment = h("textarea", { id: "f_comment" }); fComment.value = m.comment || "";
  const fDate = h("input", { id: "f_date", class: "field num", type: "date", value: m.watched_on ? String(m.watched_on).slice(0, 10) : todayStr() });
  const fRange = h("input", { id: "f_score", type: "range", min: "0.5", max: "10", step: "0.5", value: String(scoreVal), "aria-label": "点数" });
  const scoreBig = h("span", { class: "score-big num" });
  const fNoScore = h("input", { id: "f_noscore", type: "checkbox" }); fNoScore.checked = noScore;
  const svcBoxes = SERVICES.map((s) => { const c = h("input", { type: "checkbox", id: "svc_" + s.key.replace(/\W/g, "") }); c.checked = (m.services || []).map(normService).includes(s.key); return { s, c }; });
  const svcNote = h("p", { class: "svc-checked" });
  const showChecked = () => { svcNote.textContent = checked ? `${new Date(checked.at).getMonth() + 1}/${new Date(checked.at).getDate()} にウェブで調べた結果${checked.note ? "：" + checked.note : ""}` : "AI の推定か、手で選んだ内容です。"; };
  showChecked();
  const cands = h("div", { class: "cands" });
  const msg = h("p", { class: "msg", hidden: true });
  const btnSearch = h("button", { class: "btn small", type: "button", text: "AIで探す" });
  const btnCheck = h("button", { class: "btn small", type: "button", text: "配信を今調べる（ウェブ検索）" });

  const showScore = () => { scoreBig.replaceChildren(noScore ? "—" : fmtScore(scoreVal), h("small", { text: " /10" })); fRange.disabled = noScore; };
  fRange.addEventListener("input", () => { scoreVal = Number(fRange.value); showScore(); });
  fNoScore.addEventListener("change", () => { noScore = fNoScore.checked; showScore(); });
  showScore();

  const segW = h("button", { type: "button", text: "見た" });
  const segT = h("button", { type: "button", text: "見たい" });
  const watchedOnly = h("div", { class: "form" },
    h("div", { class: "score-box" },
      h("div", { class: "score-top" }, h("label", { class: "lbl", for: "f_score", text: "点数" }), scoreBig),
      fRange,
      h("label", { class: "check" }, fNoScore, "点数はあとでつける")),
    h("div", null, h("label", { class: "lbl", for: "f_date", text: "見た日" }), fDate));
  const setStatus = (s) => {
    status = s; segW.setAttribute("aria-pressed", s === "watched"); segT.setAttribute("aria-pressed", s === "want");
    watchedOnly.hidden = s !== "watched";
    fComment.placeholder = s === "watched" ? "感想・印象に残ったこと・誰と見たか など" : "見たい理由・誰のおすすめか など";
  };
  segW.addEventListener("click", () => setStatus("watched")); segT.addEventListener("click", () => setStatus("want"));
  setStatus(status);

  const fill = (r) => {
    fTitle.value = r.title || fTitle.value; fYear.value = r.year || ""; fDirector.value = r.director || "";
    fGenres.value = Array.isArray(r.genres) ? r.genres.join("、") : ""; fRuntime.value = r.runtime || ""; fSyn.value = r.synopsis || "";
    m.original_title = r.original_title || "";
    const sv = Array.isArray(r.services) ? r.services.map(normService) : [];
    svcBoxes.forEach(({ s, c }) => { c.checked = sv.includes(s.key); });
    checked = null; showChecked();
    cands.replaceChildren(h("p", { class: "note", text: "作品情報を入れました。違っていたら直してください。" }));
  };

  btnSearch.addEventListener("click", async () => {
    const q = fTitle.value.trim();
    if (!q) { msg.textContent = "タイトルを入れてから押してください。"; msg.hidden = false; return; }
    if (!hasKey()) { msg.textContent = "AI を使うには、メニューで API キーを入れてください。"; msg.hidden = false; return; }
    msg.hidden = true; btnSearch.disabled = true;
    cands.replaceChildren(h("div", { class: "status-line" }, h("span", { class: "spinner" }), "探しています…"));
    try {
      const prompt = [
        "あなたは映画に詳しい案内係です。次の入力に当てはまる映画を、可能性が高い順に最大5件挙げてください。",
        "日本で公開・配信された作品は日本の公開タイトルを使ってください。実在する作品だけを挙げ、自信がない項目は空（数値は0）にしてください。",
        "入力：" + q,
      ].join("\n");
      const res = await askJson(prompt, SEARCH_SCHEMA, { effort: "low" });
      const list = (res.candidates || []).filter((r) => r && r.title);
      if (!list.length) cands.replaceChildren(h("p", { class: "note", text: "見つかりませんでした。タイトルを変えるか、そのまま手で入力してください。" }));
      else cands.replaceChildren(h("p", { class: "note", text: "当てはまる作品を選んでください" }), ...list.map((r) =>
        h("button", { class: "cand", type: "button", onclick: () => fill(r) },
          h("b", { text: r.title }),
          h("span", { class: "meta", text: [r.original_title && r.original_title !== r.title ? r.original_title : null, r.year || null, r.director].filter(Boolean).join(" · ") }))));
    } catch (e) {
      cands.replaceChildren(h("p", { class: "note", text: aiErrorText(e) || "やめました。" }));
    } finally { btnSearch.disabled = false; }
  });

  btnCheck.addEventListener("click", async () => {
    const title = fTitle.value.trim();
    if (!title) { msg.textContent = "タイトルを入れてから押してください。"; msg.hidden = false; return; }
    if (!hasKey()) { msg.textContent = "AI を使うには、メニューで API キーを入れてください。"; msg.hidden = false; return; }
    btnCheck.disabled = true; const label = btnCheck.textContent; btnCheck.textContent = "調べています（30秒ほど）…";
    try {
      const r = await checkStreaming({ title, year: Number(fYear.value) || null, original_title: m.original_title });
      const sv = r.services.map(normService);
      svcBoxes.forEach(({ s, c }) => { c.checked = sv.includes(s.key); });
      checked = { at: new Date().toISOString(), note: r.note }; showChecked();
      toast("配信状況を更新しました。保存すると記録に残ります");
    } catch (e) { toast(aiErrorText(e) || "やめました"); }
    finally { btnCheck.disabled = false; btnCheck.textContent = label; }
  });

  const btnSave = h("button", { class: "btn primary block", type: "button", text: "保存する" });
  btnSave.addEventListener("click", async () => {
    const title = fTitle.value.trim();
    if (!title) { msg.textContent = "タイトルを入れてください。"; msg.hidden = false; fTitle.focus(); return; }
    const year = Number(fYear.value) || null;
    if (isNew && !dupConfirmed) {
      const d = findMovie(title, year);
      if (d) { msg.textContent = `「${d.title}」はすでに${d.status === "watched" ? "見た" : "見たい"}に記録があります。もう1件記録するなら、もう一度押してください。`; msg.hidden = false; dupConfirmed = true; btnSave.textContent = "それでも保存する"; return; }
    }
    const data = {
      title: title.slice(0, 200), original_title: String(m.original_title || "").slice(0, 200), year,
      director: fDirector.value.trim().slice(0, 120),
      genres: fGenres.value.split(/[、,，/／]/).map((s) => s.trim()).filter(Boolean).slice(0, 6),
      runtime: Number(fRuntime.value) || null, synopsis: fSyn.value.trim().slice(0, 600),
      services: svcBoxes.filter(({ c }) => c.checked).map(({ s }) => s.key),
      services_checked_at: checked ? checked.at : null, services_note: checked ? checked.note : "",
      status, comment: fComment.value.trim().slice(0, 4000),
      score: status === "watched" && !noScore ? scoreVal : null,
      watched_on: status === "watched" ? (fDate.value || todayStr()) : null,
    };
    btnSave.disabled = true; btnSave.textContent = "保存しています…";
    const ok = movie ? await updateMovie(movie.id, data) : await addMovies([data]);
    if (ok) { closeSheet(); toast(status === "watched" ? "見た映画に記録しました" : "見たいに保存しました"); if (S.view !== status && S.view !== "recs") setView(status); }
    else { btnSave.disabled = false; btnSave.textContent = "保存する"; }
  });

  let delArmed = false, delTimer;
  const btnDel = movie ? h("button", { class: "btn danger block", type: "button", text: "この記録を削除" }) : null;
  if (btnDel) btnDel.addEventListener("click", async () => {
    if (!delArmed) { delArmed = true; btnDel.textContent = "本当に削除する（もう一度押す）"; delTimer = setTimeout(() => { delArmed = false; btnDel.textContent = "この記録を削除"; }, 4000); return; }
    clearTimeout(delTimer); btnDel.disabled = true;
    if (await removeMovie(movie.id)) { closeSheet(); toast("削除しました"); } else btnDel.disabled = false;
  });
  sheetCleanup = () => clearTimeout(delTimer);

  const body = h("div", { class: "form" },
    h("div", null, h("label", { class: "lbl", for: "f_title", text: "タイトル" }), h("div", { class: "title-row" }, fTitle, btnSearch)),
    cands,
    h("div", { class: "seg", role: "group", "aria-label": "記録の種類" }, segW, segT),
    watchedOnly,
    h("div", null, h("label", { class: "lbl", for: "f_comment", text: "コメント" }), fComment),
    h("details", { open: (isNew || markingWatched) ? null : true },
      h("summary", { text: "作品情報（公開年・監督・配信）" }),
      h("div", { class: "form", style: "margin-top:12px" },
        h("div", { class: "two" }, fYear, fRuntime), fDirector, fGenres, fSyn,
        h("div", null, h("span", { class: "lbl", text: "配信（見放題）" }),
          h("div", { class: "svc-checks" }, svcBoxes.map(({ s, c }) => h("label", { class: "check" }, c, s.label))),
          svcNote),
        btnCheck)),
    msg, btnSave, btnDel);
  openSheet(isNew ? "映画を記録する" : (markingWatched ? "見た記録をつける" : "記録を編集"), body);
  if (isNew) setTimeout(() => fTitle.focus(), 250);
}

// ============================================================
// メニュー
// ============================================================
function parseCsv(text) {
  const rows = []; let row = [], cell = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(cell); cell = ""; }
    else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; row.push(cell); rows.push(row); row = []; cell = ""; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return rows.filter((r) => r.some((x) => x.trim()));
}
function parseNfDate(s) {
  s = String(s || "").trim();
  let m = s.match(/^(\d{4})[\/\-.](\d{1,2})[\/\-.](\d{1,2})/);
  if (m) return `${m[1]}-${m[2].padStart(2, "0")}-${m[3].padStart(2, "0")}`;
  m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})/);
  if (m) { const y = m[3].length === 2 ? "20" + m[3] : m[3]; return `${y}-${m[1].padStart(2, "0")}-${m[2].padStart(2, "0")}`; }
  return null;
}
const SERIES_RE = /シーズン|Season|エピソード|Episode|第\s*\d+\s*話|第\s*\d+\s*章|Chapter|リミテッドシリーズ|Limited Series|Part\s*\d|パート\s*\d|Volume\s*\d|Vol\.\s*\d|Book\s*\d/i;

function netflixSection() {
  const fileIn = h("input", { id: "nfFile", type: "file", accept: ".csv,text/csv" });
  const area = h("div", { class: "form" });
  fileIn.addEventListener("change", async () => {
    const f = fileIn.files && fileIn.files[0]; if (!f) return;
    const text = (await f.text()).replace(/^﻿/, "");
    const rows = parseCsv(text);
    if (!rows.length) { area.replaceChildren(h("p", { class: "msg", text: "ファイルを読めませんでした。NetflixViewingHistory.csv を選んでください。" })); return; }
    const start = /title|タイトル/i.test(rows[0][0] || "") ? 1 : 0;
    const byTitle = new Map();
    for (const r of rows.slice(start)) {
      const title = String(r[0] || "").trim(); if (!title) continue;
      const date = parseNfDate(r[1]);
      const prev = byTitle.get(title);
      if (!prev || (date && (!prev.date || date > prev.date))) byTitle.set(title, { title, date });
    }
    const items = [...byTitle.values()].map((it) => ({ ...it, series: SERIES_RE.test(it.title) || /: .+: /.test(it.title), dup: !!findMovie(it.title) }));
    const boxes = items.map((it) => {
      const c = h("input", { type: "checkbox" }); c.checked = !it.series && !it.dup;
      return { it, c, el: h("label", { class: "check" }, c, h("span", { text: it.title + (it.dup ? "（記録済み）" : "") }), h("span", { class: "d num", text: fmtDate(it.date) })) };
    });
    const showSeries = h("input", { type: "checkbox", id: "nfSeries" });
    const applyFilter = () => boxes.forEach((b) => { b.el.hidden = b.it.series && !showSeries.checked; });
    showSeries.addEventListener("change", applyFilter); applyFilter();
    const go = h("button", { class: "btn primary block", type: "button", text: "選んだ作品を「見た」に追加" });
    const prog = h("p", { class: "note" });
    go.addEventListener("click", async () => {
      const pick = boxes.filter((b) => b.c.checked).map((b) => b.it);
      if (!pick.length) { prog.textContent = "追加する作品を選んでください。"; return; }
      go.disabled = true; prog.textContent = `${pick.length} 本を追加しています…`;
      const made = await addMovies(pick.map((it) => ({ title: it.title.slice(0, 200), original_title: "", year: null, director: "", genres: [], runtime: null, synopsis: "", services: ["Netflix"], status: "watched", score: null, comment: "", watched_on: it.date || null })));
      if (made) { prog.textContent = `${made.length} 本を追加しました。点数とコメントは「見た」の一覧から1本ずつつけられます。`; go.textContent = "追加しました"; }
      else { go.disabled = false; prog.textContent = ""; }
    });
    area.replaceChildren(
      h("p", { class: "note", text: `${items.length} 件を読み込みました（映画らしいもの ${items.filter((i) => !i.series).length} 件）。ドラマのエピソードは最初から外してあります。` }),
      h("label", { class: "check" }, showSeries, "ドラマ・シリーズも表示する"),
      h("div", { class: "import-list" }, boxes.map((b) => b.el)), go, prog);
  });
  return h("div", { class: "section" },
    h("h3", { text: "Netflix の視聴履歴を取り込む" }),
    h("ol", { class: "steps" },
      h("li", { text: "Safari で netflix.com を開いてログインする" }),
      h("li", { text: "アカウント → プロフィールを選ぶ → 視聴履歴" }),
      h("li", { text: "いちばん下の「すべてダウンロード」で CSV を保存する" }),
      h("li", { text: "下のボタンでそのファイルを選ぶ" })),
    h("p", { text: "Amazon プライムビデオと U-NEXT は視聴履歴を書き出す機能がないため、取り込めません。" }),
    fileIn, area);
}

function keySection() {
  const state = h("p", { class: "key-state " + (hasKey() ? "ok" : "ng"), text: hasKey() ? "API キーは入っています（この端末だけに保存）" : "API キーがまだ入っていません" });
  const input = h("input", { id: "f_key", class: "field", type: "password", autocomplete: "off", placeholder: "sk-ant-api03-…", value: "" });
  const save = h("button", { class: "btn primary small", type: "button", text: "確かめて保存" });
  const del = h("button", { class: "btn small", type: "button", text: "キーを消す", hidden: !hasKey() });
  save.addEventListener("click", async () => {
    const k = input.value.trim();
    if (!k) { input.focus(); return; }
    save.disabled = true; save.textContent = "確かめています…";
    const r = await testKey(k);
    save.disabled = false; save.textContent = "確かめて保存";
    if (r.ok) { setKey(k); input.value = ""; state.className = "key-state ok"; state.textContent = "保存しました。AI が使えます"; del.hidden = false; render(); }
    else { state.className = "key-state ng"; state.textContent = aiErrorText(r.error); }
  });
  del.addEventListener("click", () => { setKey(""); state.className = "key-state ng"; state.textContent = "キーを消しました"; del.hidden = true; render(); });
  const c = monthCost();
  return h("div", { class: "section", id: "sec-key" },
    h("h3", { text: "Claude の API キー（AI 機能）" }),
    h("p", { text: "platform.claude.com（Claude Console）の「API Keys」で作ったキーを貼り付けます。キーはこの端末の中だけに保存され、Claude 以外には送られません。" }),
    state, input, h("div", { class: "row-actions" }, save, del),
    h("p", { class: "ai-cost num", text: `今月のAI利用（この端末）：約${Math.round(c.yen)}円・${c.calls}回（1ドル150円で計算した目安）` }),
    h("p", { text: "使いすぎが心配なら、Claude Console の「Limits」で月の上限額を決めておくと安心です。" }));
}

function openMenu(focus) {
  const nameIn = h("input", { id: "f_name", class: "field", type: "text", value: S.name, maxlength: "20" });
  const nameBtn = h("button", { class: "btn small", type: "button", text: "変更する" });
  nameBtn.addEventListener("click", async () => {
    const v = nameIn.value.trim().slice(0, 20); if (!v) return;
    nameBtn.disabled = true;
    try { await db.setState({ name: v }); S.name = v; render(); toast("呼び名を「" + v + "」にしました"); }
    catch (e) { toast(dbErrorText(e)); }
    nameBtn.disabled = false;
  });

  const exportBtn = h("button", { class: "btn block", type: "button", text: "記録をファイルに書き出す（JSON）" });
  exportBtn.addEventListener("click", () => {
    const d = new Date(); const stamp = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
    const blob = new Blob([JSON.stringify({ exportedAt: d.toISOString(), movies: S.movies }, null, 2)], { type: "application/json" });
    const a = h("a", { href: URL.createObjectURL(blob), download: `cinema-techo_${stamp}.json` });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  });

  const standalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  const logout = h("button", { class: "btn danger block", type: "button", text: "ログアウト" });
  logout.addEventListener("click", async () => { await db.signOut(); location.reload(); });

  const body = h("div", null,
    standalone ? null : h("div", { class: "section" },
      h("h3", { text: "iPhone のホーム画面に置く" }),
      h("ol", { class: "steps" },
        h("li", { text: "この画面を Safari で開いていることを確かめる" }),
        h("li", { text: "画面下の「…」→「共有」（または四角に↑の共有ボタン）" }),
        h("li", { text: "一覧を下にスクロールして「ホーム画面に追加」" }),
        h("li", { text: "「Webアプリとして開く」がオンのまま「追加」" })),
      h("p", { text: "ホーム画面のアイコンから開くと、普通のアプリと同じように全画面で動きます。最初の1回だけ、そこでもう一度ログインしてください。" })),
    keySection(),
    h("div", { class: "section" },
      h("h3", { text: "呼び名" }),
      h("p", { text: "あいさつや AI の答えで使う名前です。" }),
      h("div", { class: "ask-row" }, nameIn, nameBtn)),
    netflixSection(),
    h("div", { class: "section" },
      h("h3", { text: "バックアップ" }),
      h("p", { text: isDemo ? "お試しモードの記録はこの端末の中だけにあります。" : "記録はクラウド（Supabase）に保存されているので、機種変更しても消えません。念のため手元にも残したいときに使います。" }),
      exportBtn),
    isDemo ? null : h("div", { class: "section" }, h("h3", { text: "アカウント" }), logout));
  openSheet("メニュー", body);
  if (focus === "key") setTimeout(() => { const el = document.getElementById("sec-key"); if (el) el.scrollIntoView({ block: "start" }); const k = document.getElementById("f_key"); if (k) k.focus(); }, 250);
}

// ============================================================
// 起動・ログイン
// ============================================================
function gate(...kids) { $("#gate").hidden = false; $("#app").hidden = true; $("#gateBody").replaceChildren(...kids); }

function showSetupNeeded() {
  gate(h("p", { text: "記録の保存先（Supabase）がまだ設定されていません。セットアップ手順（README）に沿って config.js に値を入れてください。" }),
    h("p", { style: "margin-top:12px", text: "設定する前に画面と動きだけ試すこともできます。" }),
    h("a", { class: "btn block", style: "display:block;text-align:center;text-decoration:none;margin-top:12px", href: "?demo", text: "お試しモードで開く" }));
}

function showLogin() {
  const email = h("input", { id: "f_email", class: "field", type: "email", autocomplete: "username", placeholder: "メールアドレス", required: true });
  const pw = h("input", { id: "f_pw", class: "field", type: "password", autocomplete: "current-password", placeholder: "パスワード", required: true });
  const err = h("p", { class: "err", hidden: true });
  const btn = h("button", { class: "btn primary block", type: "submit", text: "ログイン" });
  const form = h("form", null, email, pw, btn, err);
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    btn.disabled = true; btn.textContent = "ログインしています…"; err.hidden = true;
    try { await db.signIn(email.value.trim(), pw.value); await startApp(); }
    catch (x) { err.textContent = dbErrorText(x); err.hidden = false; btn.disabled = false; btn.textContent = "ログイン"; }
  });
  gate(h("p", { style: "margin-bottom:14px", text: "Supabase で作ったアカウントでログインしてください。一度ログインすると、次からは開くだけで使えます。" }), form);
}

async function startApp() {
  $("#gate").hidden = true; $("#app").hidden = false;
  $("#demoFlag").hidden = !isDemo;
  render();
  try {
    const st = await db.getState();
    if (st && st.name) S.name = st.name;
    if (st && st.last_result) S.result = st.last_result;
  } catch (e) { /* 呼び名などが読めなくても記録は使える */ }
  await reloadMovies();
}

document.querySelectorAll(".tab[data-view]").forEach((t) => t.addEventListener("click", () => setView(t.dataset.view)));
$("#btnAdd").addEventListener("click", () => openEditor(null, { status: S.view === "want" ? "want" : "watched" }));
$("#btnMenu").addEventListener("click", () => openMenu());
$("#qWatched").addEventListener("input", renderWatched);
$("#sortWatched").addEventListener("change", renderWatched);
$("#qWant").addEventListener("input", renderWant);
$("#btnAsk").addEventListener("click", askAi);
$("#askBox").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); askAi(); } });
// 別の端末で記録したものを、アプリに戻ってきたときに読み直す
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && !$("#app").hidden && !S.busy) reloadMovies(); });

(async () => {
  $("#gateName").textContent = S.name + "の";
  if (!isDemo && !isConfigured()) return showSetupNeeded();
  try {
    const s = await db.session();
    if (s) await startApp(); else showLogin();
  } catch (e) {
    gate(h("p", { class: "err", text: dbErrorText(e) }), h("button", { class: "btn block", onclick: () => location.reload(), text: "もう一度読み込む" }));
  }
})();
