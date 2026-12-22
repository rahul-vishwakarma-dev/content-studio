// Receives YouTube Studio numbers from tools/yt_studio.py (GitHub Actions) and saves them (project content-studio, function "youtube").
// Auth: GitHub Actions OIDC token, as in the "ingest" function. Only this repo's main branch may write; no Google keys are kept here.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import { createRemoteJWKSet, jwtVerify } from "npm:jose@5";

const JWKS = createRemoteJWKSet(new URL("https://token.actions.githubusercontent.com/.well-known/jwks"));
const REPO_ID = "1448470760";
const TABLES: Record<string, string> = {   // table -> its key
  yt_studio_daily: "channel,day",
  yt_studio_video: "channel,as_of,video_id",
  yt_studio_breakdown: "channel,as_of,kind,key",
  yt_retention: "channel,video_id",
};

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("method", { status: 405 });
  try {
    const tok = (req.headers.get("authorization") || "").replace(/^Bearer /, "");
    const { payload } = await jwtVerify(tok, JWKS, { issuer: "https://token.actions.githubusercontent.com", audience: "content-studio" });
    if (String(payload.repository_id) !== REPO_ID || payload.ref !== "refs/heads/main") throw new Error("repo/ref");
  } catch (e) {
    return Response.json({ error: "unauthorized", why: String(e).slice(0, 120) }, { status: 401 });
  }
  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const body = await req.json();
  if (body.read_retention) {   // which retention curves are saved already, and from which day
    const { data, error } = await db.from("yt_retention").select("video_id,as_of").eq("channel", body.read_retention);
    return error ? Response.json({ error: error.message }, { status: 500 }) : Response.json(data);
  }
  const out: Record<string, number> = {};
  for (const [table, onConflict] of Object.entries(TABLES)) {
    const rows = body[table];
    if (!rows?.length) continue;
    const { error } = await db.from(table).upsert(rows, { onConflict });
    if (error) return Response.json({ error: `${table}: ${error.message}`, saved: out }, { status: 500 });
    out[table] = rows.length;
  }
  return Response.json(out);
});
