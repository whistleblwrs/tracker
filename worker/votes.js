// WhistleBlwrs fan votes — Cloudflare Worker + D1 + Turnstile
// Bindings: DB (D1), TURNSTILE_SECRET (secret, also used to scramble the device code)
const ORIGINS = ['https://whistleblwrs.com', 'https://www.whistleblwrs.com'];
const CASE = /^\d{3}[a-z]?$/;

function cors(req) {
  const o = req.headers.get('Origin') || '';
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) ? o : ORIGINS[0],
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'content-type',
    'Vary': 'Origin',
  };
}
const json = (req, body, status = 200, extra = {}) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', ...cors(req), ...extra } });

async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

async function tally(env, id) {
  const { results } = await env.DB.prepare('SELECT v, COUNT(*) n FROM votes WHERE case_id=? AND ok=1 GROUP BY v').bind(id).all();
  const t = { yes: 0, no: 0 };
  for (const r of results) t[r.v] = r.n;
  return t;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });

    if (req.method === 'GET' && url.pathname === '/votes') {
      const id = url.searchParams.get('case') || '';
      if (!CASE.test(id)) return json(req, { error: 'bad case' }, 400);
      return json(req, await tally(env, id), 200, { 'Cache-Control': 'public, max-age=30' });
    }

    // Totals for every case (no personal data) — used by the weekly GitHub backup and board previews
    if (req.method === 'GET' && url.pathname === '/export') {
      const { results } = await env.DB.prepare('SELECT case_id, v, COUNT(*) n FROM votes WHERE ok=1 GROUP BY case_id, v').all();
      const out = {};
      for (const r of results) (out[r.case_id] ||= { yes: 0, no: 0 })[r.v] = r.n;
      return json(req, { updated: new Date().toISOString(), cases: out }, 200, { 'Cache-Control': 'public, max-age=300' });
    }

    if (req.method === 'POST' && url.pathname === '/vote') {
      const origin = req.headers.get('Origin') || '';
      if (!ORIGINS.includes(origin)) return json(req, { error: 'origin' }, 403);
      let b; try { b = await req.json(); } catch { return json(req, { error: 'body' }, 400); }
      const id = String(b.case || ''), v = b.v;
      if (!CASE.test(id) || !['yes', 'no'].includes(v)) return json(req, { error: 'bad vote' }, 400);

      const ip = req.headers.get('CF-Connecting-IP') || '';
      // 1. Bot check (Turnstile)
      const tv = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
        method: 'POST', body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: b.token || '', remoteip: ip }),
      }).then(r => r.json()).catch(() => ({ success: false }));
      if (!tv.success) return json(req, { error: 'bot check failed' }, 403);

      // 2. One vote per device per case (scrambled code, never the raw IP)
      const ua = req.headers.get('User-Agent') || '';
      const who = await sha(ip + '|' + ua + '|' + env.TURNSTILE_SECRET);
      const now = Date.now();

      // 3. Burst filter: more than 40 votes from one code in an hour are kept but not counted
      const r = await env.DB.prepare('SELECT COUNT(*) n FROM votes WHERE who=? AND ts>?').bind(who, now - 3600e3).first();
      const ok = (r?.n || 0) < 40 ? 1 : 0;

      await env.DB.prepare('INSERT OR IGNORE INTO votes (case_id, who, v, ts, ok) VALUES (?, ?, ?, ?, ?)').bind(id, who, v, now, ok).run();
      return json(req, await tally(env, id));
    }

    return json(req, { error: 'not found' }, 404);
  },
};
