import http from 'node:http';

const PORT = Number(process.env.PORT || 8787);
const API_KEY = process.env.GEMINI_API_KEY;
const MODEL = process.env.GEMINI_MODEL || 'gemini-3.5-flash-lite';
const MAX_TEXT = 500;
const hits = new Map();
const cache = new Map(); // repeated words do not use the free quota

function send(res, status, data) {
  res.writeHead(status, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
  res.end(JSON.stringify(data));
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/health') return send(res, 200, { ok: true, service: 'Roman Urdu AI' });
  if (req.method !== 'POST' || req.url !== '/v1/convert') return send(res, 404, { error: 'Not found' });

  // Basic per-IP throttling; add real user authentication before public production use.
  // Behind Render's proxy the real client IP is in x-forwarded-for.
  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || req.socket.remoteAddress || 'unknown';
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter(t => now - t < 60_000);
  if (recent.length >= 20) return send(res, 429, { error: 'Rate limit exceeded' });
  recent.push(now); hits.set(ip, recent);

  if (!API_KEY) return send(res, 503, { error: 'Server API key is not configured' });
  let raw = '';
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > 12_000) return send(res, 413, { error: 'Request too large' });
  }
  let body;
  try { body = JSON.parse(raw || '{}'); } catch { return send(res, 400, { error: 'Invalid JSON' }); }
  const text = String(body.text || '').trim();
  const context = String(body.context || '').slice(-160);
  if (!text || text.length > MAX_TEXT) return send(res, 400, { error: 'Text must be 1–500 characters' });

  try {
    const prompt = `Convert the Roman Urdu input into natural Pakistani Urdu script. Return ONLY the Urdu-script conversion, with no explanation, quotes, or alternatives. Preserve intended meaning, colloquial Pakistani usage, names, and punctuation. If the input is ambiguous, choose the most likely meaning using the context. Context before the input: ${context || '(none)'}
Roman Urdu input: ${text}`;
    const key = `${context}\n${text}`;
    if (cache.has(key)) return send(res, 200, { urdu: cache.get(key) });
    const upstream = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${MODEL}:generateContent`, {
      method: 'POST',
      headers: { 'x-goog-api-key': API_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }], generationConfig: { maxOutputTokens: 512 } }),
      signal: AbortSignal.timeout(10_000)
    });
    const data = await upstream.json();
    if (!upstream.ok) {
      console.error('Gemini error', upstream.status, data?.error?.message);
      return send(res, upstream.status === 429 ? 429 : 502, { error: 'AI provider request failed' });
    }
    let output = (data.candidates?.[0]?.content?.parts || []).filter(p => !p.thought).map(p => p.text || '').join('');
    output = String(output).trim();
    if (!output || output.length > 300) return send(res, 502, { error: 'AI returned an invalid result' });
    if (cache.size >= 5000) cache.delete(cache.keys().next().value);
    cache.set(key, output);
    return send(res, 200, { urdu: output });
  } catch {
    return send(res, 502, { error: 'AI service temporarily unavailable' });
  }
});

server.listen(PORT, '0.0.0.0', () => console.log(`Roman Urdu AI backend listening on ${PORT}`));
