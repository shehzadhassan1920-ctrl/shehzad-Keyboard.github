export default {
  async fetch(req, env) {
    const json = (data, status = 200) => Response.json(data, { status });
    if (new URL(req.url).pathname === '/health') return json({ ok: true, key: !!env.GEMINI_API_KEY });
    if (req.method !== 'POST' || new URL(req.url).pathname !== '/v1/convert') return json({ error: 'Not found' }, 404);
    const body = await req.json().catch(() => ({}));
    const text = String(body.text || '').trim();
    if (!text || text.length > 100) return json({ error: 'Bad text' }, 400);
    const prompt = `Convert this Roman Urdu into Pakistani Urdu script. Return ONLY the Urdu, nothing else: ${text}`;
    const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent', {
      method: 'POST',
      headers: { 'x-goog-api-key': env.GEMINI_API_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] })
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) return json({ error: data.error?.message || 'AI failed' }, 502);
    const urdu = (data.candidates?.[0]?.content?.parts || []).filter(p => !p.thought).map(p => p.text || '').join('').trim();
    return urdu ? json({ urdu }) : json({ error: 'Empty' }, 502);
  }
};
