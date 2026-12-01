// 記録の保存先。本番は Supabase、URL に ?demo を付けるとこの端末だけに保存するお試しモード
import { SUPABASE_URL, SUPABASE_ANON_KEY } from "../config.js";
import { store } from "./util.js";

export const isDemo = new URLSearchParams(location.search).has("demo");
export const isConfigured = () => !!(SUPABASE_URL && SUPABASE_ANON_KEY);

const FIELDS = ["title", "original_title", "year", "director", "genres", "runtime", "synopsis", "services",
  "services_checked_at", "services_note", "status", "score", "comment", "watched_on"];
function pick(m) { const o = {}; for (const k of FIELDS) if (k in m) o[k] = m[k]; return o; }

let client = null;
async function sb() {
  if (!client) {
    const { createClient } = await import("../vendor/supabase.js");
    client = createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
      auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false, storageKey: "cinema-techo-auth" },
    });
  }
  return client;
}
function check(error) { if (error) throw error; }

const remote = {
  async session() { const c = await sb(); const { data } = await c.auth.getSession(); return data.session; },
  async signIn(email, password) { const c = await sb(); const { error } = await c.auth.signInWithPassword({ email, password }); check(error); },
  async signOut() { const c = await sb(); await c.auth.signOut(); },
  async listMovies() {
    const c = await sb(); const all = [];
    for (let from = 0; ; from += 1000) {
      const { data, error } = await c.from("movies").select("*").order("created_at", { ascending: true }).range(from, from + 999);
      check(error); all.push(...data);
      if (data.length < 1000) break;
    }
    return all;
  },
  async insertMovies(rows) {
    const c = await sb(); const out = [];
    for (let i = 0; i < rows.length; i += 200) {
      const { data, error } = await c.from("movies").insert(rows.slice(i, i + 200).map(pick)).select();
      check(error); out.push(...data);
    }
    return out;
  },
  async updateMovie(id, patch) {
    const c = await sb();
    const { data, error } = await c.from("movies").update({ ...pick(patch), updated_at: new Date().toISOString() }).eq("id", id).select().single();
    check(error); return data;
  },
  async deleteMovie(id) { const c = await sb(); const { error } = await c.from("movies").delete().eq("id", id); check(error); },
  async getState() { const c = await sb(); const { data, error } = await c.from("app_state").select("*").maybeSingle(); check(error); return data; },
  async setState(patch) {
    const c = await sb(); const s = await remote.session();
    const { error } = await c.from("app_state").upsert({ user_id: s.user.id, ...patch, updated_at: new Date().toISOString() });
    check(error);
  },
};

// お試しモード：この端末の localStorage に保存
const KEY = "cinema.demo.movies", SKEY = "cinema.demo.state";
const local = {
  async session() { return { user: { id: "demo", email: "demo" } }; },
  async signIn() {}, async signOut() {},
  async listMovies() { return store.get(KEY, []); },
  async insertMovies(rows) {
    const now = new Date().toISOString();
    const made = rows.map((r) => ({ id: crypto.randomUUID(), created_at: now, updated_at: now, services_checked_at: null, services_note: "", ...pick(r) }));
    store.set(KEY, [...store.get(KEY, []), ...made]); return made;
  },
  async updateMovie(id, patch) {
    const all = store.get(KEY, []); const i = all.findIndex((m) => m.id === id);
    if (i < 0) throw new Error("not found");
    all[i] = { ...all[i], ...pick(patch), updated_at: new Date().toISOString() }; store.set(KEY, all); return all[i];
  },
  async deleteMovie(id) { store.set(KEY, store.get(KEY, []).filter((m) => m.id !== id)); },
  async getState() { return store.get(SKEY, null); },
  async setState(patch) { store.set(SKEY, { ...(store.get(SKEY, {}) || {}), ...patch }); },
};

export const db = isDemo ? local : remote;

export function dbErrorText(e) {
  const msg = String((e && (e.message || e.error_description)) || "");
  if (/invalid login credentials/i.test(msg)) return "メールアドレスかパスワードが違います。";
  if (/email not confirmed/i.test(msg)) return "このアカウントはまだ確認されていません。Supabase で「Auto Confirm」を付けて作り直してください。";
  if (/jwt|session|not authenticated|401/i.test(msg)) return "ログインが切れました。メニューからログアウトして、もう一度ログインしてください。";
  if (/fetch|network|load failed/i.test(msg)) return "通信できませんでした。電波の状態を確かめて、もう一度試してください。";
  if (/relation .* does not exist|could not find the table/i.test(msg)) return "Supabase にテーブルがありません。セットアップ手順の SQL を実行してください。";
  return "保存できませんでした（" + msg.slice(0, 80) + "）";
}
