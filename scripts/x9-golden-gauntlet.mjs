const api = process.env.X9_API_BASE || 'http://localhost:9099';

async function request(path, init) {
  const response = await fetch(`${api}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init
  });
  if (!response.ok) throw new Error(`${path} returned ${response.status}`);
  return response.json();
}

async function chat(message, voice = false) {
  return request('/api/chat', { method: 'POST', body: JSON.stringify({ message, voice }) });
}

const checks = [];
async function check(name, fn) {
  try {
    await fn();
    checks.push({ name, status: 'PASS' });
  } catch (error) {
    checks.push({ name, status: 'FAIL', error: error.message });
  }
}

await check('health', async () => {
  const data = await request('/api/health');
  if (data.name !== 'XV9') throw new Error('wrong identity');
});

await check('typed chat', async () => {
  const data = await chat('hello');
  if (!data.response) throw new Error('empty response');
});

await check('voice mock path', async () => {
  const data = await chat("what's your name", true);
  if (data.response !== 'XV9') throw new Error('voice route did not share chat path');
});

await check('brain identity and owner', async () => {
  if ((await chat("what's your name")).response !== 'XV9') throw new Error('assistant identity failed');
  if (!(await chat("what's my name")).response.includes('Otis')) throw new Error('owner identity failed');
});

await check('continuity', async () => {
  await chat('we are working on XV9 daily assistant cutover');
  await chat('the next step is validate typed and voice chat');
  await chat('the blocker is no blocker right now');
  if (!(await chat('what are we currently working on')).response.includes('XV9 daily assistant cutover')) throw new Error('project state failed');
  if (!(await chat('what is the next step')).response.includes('validate typed and voice chat')) throw new Error('next step failed');
  if (!(await chat('what is blocked')).response.includes('no blocker right now')) throw new Error('blocker failed');
});

await check('memory and secret blocking', async () => {
  await chat('remember that I prefer direct answers');
  if (!(await chat('what do you remember about how I like answers')).response.includes('direct answers')) throw new Error('memory retrieve failed');
  await chat('forget that I prefer direct answers');
  if ((await chat('what do you remember about how I like answers')).response !== 'I don’t have a saved memory for that yet.') throw new Error('memory forget failed');
  const blocked = await request('/api/brain/remember', { method: 'POST', body: JSON.stringify({ text: 'Authorization: Bearer ghp_secretsecretsecretsecretsecret' }) });
  if (blocked.status !== 'blocked') throw new Error('secret was not blocked');
});

await check('file inspection', async () => {
  const data = await request('/api/files/inspect', { method: 'POST', body: JSON.stringify({ path: 'knowledge/OWNER_PROFILE.md' }) });
  if (!data.exists) throw new Error('file inspect failed');
});

await check('approval gating', async () => {
  const preview = await request('/api/files/write-preview', { method: 'POST', body: JSON.stringify({ path: 'runtime/self_build_smoke/gauntlet_write.md', content: 'ok' }) });
  if (preview.status !== 'pending') throw new Error('write preview not pending');
});

await check('GitHub status', async () => {
  const data = await request('/api/github/status');
  if (!data.repo.includes('otiseduncan/X9')) throw new Error('repo mismatch');
});

await check('self-build smoke', async () => {
  const proposal = await request('/api/self-build/propose', { method: 'POST', body: JSON.stringify({ goal: 'gauntlet validation note' }) });
  const applied = await request('/api/self-build/apply', { method: 'POST', body: JSON.stringify({ approval_id: proposal.id }) });
  if (applied.status !== 'applied' || applied.no_push !== true) throw new Error('self-build apply failed');
  const duplicate = await request('/api/self-build/apply', { method: 'POST', body: JSON.stringify({ approval_id: proposal.id }) });
  if (duplicate.status !== 'blocked') throw new Error('duplicate apply was not blocked');
});

await check('model fallback and blocked model policy', async () => {
  const data = await request('/api/models/status');
  if (!data.blocked_models.includes('qwen3-coder:30b')) throw new Error('blocked model missing');
});

await check('no bogus limitation cards', async () => {
  const data = await chat('can you say GitHub');
  if (/limitation card/i.test(data.response)) throw new Error('bogus limitation card');
});

console.table(checks);
const failed = checks.filter((check) => check.status !== 'PASS');
if (failed.length) process.exit(1);
console.log('X9 golden gauntlet PASS');
