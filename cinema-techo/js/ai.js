// Claude API の呼び出し。API キーはこの端末の中（localStorage）だけに保存する
import Anthropic from "../vendor/anthropic.js";
import { store } from "./util.js";

const MODEL = "claude-opus-5-5";
// 断られたときは API 側で自動的に別のモデルに切り替える（server-side fallback）
const BETAS = ["server-side-fallback-2026-07-01"];
const KEY_STORE = "cinema.apiKey";

export const getKey = () => store.get(KEY_STORE, "");
export const setKey = (k) => (k ? store.set(KEY_STORE, k) : store.del(KEY_STORE));
export const hasKey = () => !!getKey();

function client() {
  const apiKey = getKey();
  if (!apiKey) throw { code: "no_key" };
  return new Anthropic({ apiKey, dangerouslyAllowBrowser: true, maxRetries: 2 });
}

// ---- 利用額の目安（この端末の分だけ。1ドル=150円で計算） ----
const PRICE_IN = 4 / 1e6, PRICE_OUT = 20 / 1e6, PRICE_SEARCH = 10 / 1000, YEN = 150;
function addCost(usage) {
  if (!usage) return;
  const inTok = (usage.input_tokens || 0) + (usage.cache_creation_input_tokens || 0) * 1.25 + (usage.cache_read_input_tokens || 0) * 0.1;
  const usd = inTok * PRICE_IN + (usage.output_tokens || 0) * PRICE_OUT + ((usage.server_tool_use && usage.server_tool_use.web_search_requests) || 0) * PRICE_SEARCH;
  const month = new Date().toISOString().slice(0, 7);
  const cur = store.get("cinema.cost", { month, yen: 0, calls: 0 });
  const next = cur.month === month ? cur : { month, yen: 0, calls: 0 };
  next.yen += usd * YEN; next.calls += 1;
  store.set("cinema.cost", next);
}
export function monthCost() {
  const month = new Date().toISOString().slice(0, 7);
  const cur = store.get("cinema.cost", null);
  return cur && cur.month === month ? cur : { month, yen: 0, calls: 0 };
}

function textOf(msg) { return msg.content.filter((b) => b.type === "text").map((b) => b.text).join(""); }
function checkStop(msg) {
  if (msg.stop_reason === "refusal") throw { code: "refused" };
  if (msg.stop_reason === "max_tokens") throw { code: "truncated" };
}
function wrap(e) {
  if (e && e.code) return e;
  if (e && (e.name === "AbortError" || e instanceof Anthropic.APIUserAbortError)) return { code: "cancelled" };
  const status = e && e.status;
  const msg = String((e && e.message) || "");
  if (status === 401) return { code: "bad_key" };
  if (status === 403) return { code: "forbidden", message: msg };
  if (status === 429) return { code: "rate_limited" };
  if (status === 529 || status >= 500) return { code: "overloaded" };
  if (status === 400 && /credit balance/i.test(msg)) return { code: "no_credit" };
  if (status === 400 && /web.search|web_search/i.test(msg)) return { code: "no_websearch" };
  if (e instanceof Anthropic.APIConnectionError) return { code: "network" };
  return { code: "unknown", message: msg };
}

export function aiErrorText(e) {
  switch (e && e.code) {
    case "cancelled": return "";
    case "no_key": return "AI を使うには、メニューで Claude の API キーを入れてください。";
    case "bad_key": return "API キーが正しくありません。メニューで入れ直してください。";
    case "no_credit": return "Claude API の残高が足りません。Claude Console でクレジットを追加してください。";
    case "rate_limited": return "AI の利用が混み合っています。1分ほど待ってからもう一度試してください。";
    case "overloaded": return "AI が混み合っています。少し待ってからもう一度試してください。";
    case "network": return "通信できませんでした。電波の状態を確かめてください。";
    case "refused": return "この内容には AI が答えられませんでした。言い方を変えて試してください。";
    case "truncated": return "AI の答えが長すぎて途中で切れました。条件をしぼって試してください。";
    case "bad_json": return "AI の答えを読み取れませんでした。もう一度試してください。";
    case "no_websearch": return "ウェブ検索が使えません。Claude Console の設定でウェブ検索をオンにしてください。";
    case "forbidden": return "この API キーでは使えません（" + String(e.message || "").slice(0, 60) + "）";
    default: return "AI でエラーが起きました（" + String((e && e.message) || "").slice(0, 80) + "）";
  }
}

// API キーが使えるか確かめる（料金のかからないモデル情報の取得で確認）
export async function testKey(key) {
  try {
    const c = new Anthropic({ apiKey: key, dangerouslyAllowBrowser: true, maxRetries: 0 });
    await c.models.retrieve(MODEL);
    return { ok: true };
  } catch (e) { return { ok: false, error: wrap(e) }; }
}

// JSON で答えてもらう（構造化出力でスキーマどおりの形を保証）
export async function askJson(prompt, schema, { effort = "medium", signal } = {}) {
  try {
    const msg = await client().beta.messages.create({
      model: MODEL, max_tokens: 16000, betas: BETAS, fallbacks: "default",
      output_config: { effort, format: { type: "json_schema", schema } },
      messages: [{ role: "user", content: prompt }],
    }, { signal });
    addCost(msg.usage);
    checkStop(msg);
    try { return JSON.parse(textOf(msg)); } catch (e) { throw { code: "bad_json" }; }
  } catch (e) { throw wrap(e); }
}

// 文章で答えてもらう（書いているそばから画面に出す）
export async function askText(prompt, { onText, signal, effort = "medium" } = {}) {
  let snapshot = "";
  try {
    const stream = client().beta.messages.stream({
      model: MODEL, max_tokens: 16000, betas: BETAS, fallbacks: "default",
      output_config: { effort },
      messages: [{ role: "user", content: prompt }],
    }, { signal });
    stream.on("text", (_delta, snap) => { snapshot = snap; if (onText) onText(snap); });
    const msg = await stream.finalMessage();
    addCost(msg.usage);
    checkStop(msg);
    return textOf(msg);
  } catch (e) { const w = wrap(e); w.partial = snapshot; throw w; }
}

// ウェブ検索で「今どこで見られるか」を調べる
export async function checkStreaming(movie, { signal } = {}) {
  const title = movie.title + (movie.year ? `（${movie.year}年）` : "") + (movie.original_title ? ` 原題：${movie.original_title}` : "");
  const prompt = [
    `日本で映画「${title}」が、今どの配信サービスで見られるかをウェブ検索で調べてください。`,
    "対象は Netflix、Prime Video（プライム会員の見放題）、U-NEXT（見放題）の3つです。レンタル・購入だけのものは「見放題ではない」として扱ってください。",
    "JustWatch や各サービスの作品ページなど、日付の新しい情報を優先してください。",
    "最後に、次の形の JSON だけを1つ書いて終えてください（説明文は JSON の前に短く書いてもかまいません）：",
    '{"services":["Netflix"],"note":"U-NEXT はレンタルのみ。2026年12月時点。（60字以内）"}',
    "services に入れてよいのは \"Netflix\" \"Prime Video\" \"U-NEXT\" だけです。見放題で配信されていなければ空配列にします。",
  ].join("\n");
  const messages = [{ role: "user", content: prompt }];
  const tools = [{ type: "web_search_20260209", name: "web_search", max_uses: 5, user_location: { type: "approximate", country: "JP" } }];
  try {
    let msg;
    for (let i = 0; i < 4; i++) {
      msg = await client().beta.messages.create({
        model: MODEL, max_tokens: 16000, betas: BETAS, fallbacks: "default",
        output_config: { effort: "low" }, tools, messages,
      }, { signal });
      addCost(msg.usage);
      if (msg.stop_reason !== "pause_turn") break;
      messages.push({ role: "assistant", content: msg.content });
    }
    checkStop(msg);
    const text = textOf(msg);
    // 最後の JSON を取り出す（前に説明文があってもよい）
    const end = text.lastIndexOf("}");
    let out = null;
    for (let i = text.lastIndexOf("{"); i >= 0; i = text.lastIndexOf("{", i - 1)) {
      try { out = JSON.parse(text.slice(i, end + 1)); break; } catch (e) { out = null; }
      if (i === 0) break;
    }
    if (!out || !Array.isArray(out.services)) throw { code: "bad_json" };
    return { services: out.services, note: String(out.note || "").slice(0, 120) };
  } catch (e) { throw wrap(e); }
}

// ---- 答えの形（構造化出力のスキーマ） ----
const MOVIE_PROPS = {
  title: { type: "string", description: "日本での公開タイトル" },
  original_title: { type: "string", description: "原題。分からなければ空文字" },
  year: { type: "integer", description: "公開年。分からなければ0" },
  director: { type: "string", description: "監督名（日本語表記）。分からなければ空文字" },
  genres: { type: "array", items: { type: "string" }, description: "ジャンル（日本語、最大4つ）" },
  runtime: { type: "integer", description: "上映時間（分）。分からなければ0" },
  synopsis: { type: "string", description: "ネタバレなしのあらすじ（80字以内）" },
  services: { type: "array", items: { type: "string", enum: ["Netflix", "Prime Video", "U-NEXT"] }, description: "日本で見放題配信されている可能性が高いもの。分からなければ空配列" },
};
const movieItem = (extra = {}) => {
  const properties = { ...MOVIE_PROPS, ...extra };
  return { type: "object", properties, required: Object.keys(properties), additionalProperties: false };
};
export const SEARCH_SCHEMA = {
  type: "object",
  properties: { candidates: { type: "array", items: movieItem() } },
  required: ["candidates"], additionalProperties: false,
};
export const REC_SCHEMA = {
  type: "object",
  properties: {
    summary: { type: "string" },
    recs: { type: "array", items: movieItem({
      reason: { type: "string", description: "すすめる理由（80字以内）" },
      match: { type: "integer", description: "合う度合い 0〜100" },
    }) },
  },
  required: ["summary", "recs"], additionalProperties: false,
};
