import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { once } from 'node:events';
import { mkdtempSync, rmSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const cwd = mkdtempSync(join(tmpdir(), 'veilwright-'));
const script = fileURLToPath(new URL('../gm.mjs', import.meta.url));
const env = { ...process.env, VEIL_MODEL_URL: '', VEIL_MODEL: '' };
/**
 * @typedef {import('../gm.mjs').Checkpoint|import('../gm.mjs').Decision|import('../gm.mjs').Duplicate} Receipt
 */

/**
 * Run the actual CLI in an isolated rehearsal directory.
 *
 * @param {...string} args - Command and optional event payload.
 * @returns {Promise<Receipt & {elapsedMs: number}>} Parsed CLI response.
 */
const call = async (...args) => {
    const { stdout } = await promisify(execFile)(process.execPath, [script, ...args], { cwd, env, timeout: 6_000 });

    return JSON.parse(stdout);
};

/**
 * Submit a test event, including deliberately invalid combinations.
 *
 * @param {number} seq - Event sequence number.
 * @param {number} day - Session index.
 * @param {string} actor - Synthetic sender.
 * @param {string} action - Requested operation.
 * @returns {Promise<Receipt & {elapsedMs: number}>} Event response with timing.
 */
const event = (seq, day, actor, action) => call('event', JSON.stringify({ seq, day, actor, action }));
const server = createServer();

try {
    const start = performance.now();

    assert.equal((await event(1, 1, 'p1', 'inspect')).cue, 'inspect');
    assert.equal((await event(2, 1, 'p2', 'bypass')).cue, 'bypass');
    const dayOneClose = await event(3, 1, 'host', 'close');

    assert.equal(dayOneClose.cue, 'checkpoint');
    assert.equal(dayOneClose.state.day, 2);
    const recalled = await event(4, 2, 'p1', 'inspect');

    assert.equal(recalled.cue, 'return');
    assert.equal(recalled.state.bypasses, 1);
    assert.equal((await event(5, 2, 'p2', 'other')).source, 'offline');
    const dayTwoClose = await event(6, 2, 'host', 'close');

    assert.equal(dayTwoClose.cue, 'checkpoint');
    assert.equal(dayTwoClose.state.day, 3);
    const elapsed = performance.now() - start;

    console.info('Six offline events across fresh processes in %d ms. Day two recalled the bypass.', Math.round(elapsed));
    const duplicate = await event(2, 1, 'p2', 'bypass');

    assert.ok(duplicate.duplicate && !duplicate.cue);
    await assert.rejects(event(2, 1, 'p1', 'bypass'), /Conflicting/);
    await assert.rejects(event(1, 1, 'p1', 'bypass'), /Conflicting/);
    await assert.rejects(event(7, 2, 'p1', 'inspect'), /Checkpoint/);
    await assert.rejects(event(8, 3, 'p1', 'inspect'), /Checkpoint/);
    await assert.rejects(event(7, 3, 'p1', 'close'), /Invalid/);
    await assert.rejects(event(0, 1, 'p1', 'inspect'), /Invalid rehearsal event/);
    await assert.rejects(event(7, 4, 'p1', 'inspect'), /Invalid rehearsal event/);
    await assert.rejects(event(7, 3, 'p9', 'inspect'), /Invalid rehearsal event/);
    await assert.rejects(call('event', '{'), /Invalid/);
    const oversized = JSON.stringify({ seq: 1, day: 1, actor: 'p1', action: 'x'.repeat(300) });

    await assert.rejects(call('event', oversized), /Expected one small event/);
    await assert.rejects(call('pause'), /Use event, status, stop or resume/);
    assert.equal((await call('stop')).stopped, true);
    await assert.rejects(event(7, 3, 'p1', 'other'), /stopped/);
    assert.equal((await call('resume')).seq, 6);
    env.VEIL_MODEL_URL = 'http://203.0.113.5:1234';
    env.VEIL_MODEL = 'mock';
    await assert.rejects(event(7, 3, 'p1', 'other'), /private LAN/);
    let requests = 0;

    server.on('request', async (req, res) => {
        requests++;
        let data = '';

        for await (const chunk of req) {
            data += chunk;
        }

        assert.equal(req.url, '/v1/chat/completions');
        assert.equal(JSON.parse(data).max_tokens, 8);
        assert.doesNotMatch(data, /p1|p2|bypass/);

        if (requests > 2) {
            return;
        }

        const content = requests === 1 ? 'wait' : 'invent an action';

        res.end(JSON.stringify({ choices: [{ message: { content } }] }));
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    env.VEIL_MODEL_URL = `http://127.0.0.1:${server.address().port}`;
    assert.equal((await event(7, 3, 'p1', 'other')).cue, 'wait');
    assert.equal((await event(8, 3, 'p2', 'other')).source, 'invalid');
    const fallback = await event(9, 3, 'p1', 'other');

    assert.equal(fallback.source, 'timeout');
    assert.equal(fallback.cue, 'observe');
    const pending = once(server, 'request');
    const interrupted = assert.rejects(event(10, 3, 'p1', 'other'), /stopped/);

    await pending;
    await call('stop');
    await interrupted;
    await call('resume');
    await assert.rejects(event(10, 3, 'p1', 'reinforce'), /Invalid/);
    const storm = await event(10, 3, 'host', 'reinforce');

    assert.equal(storm.cue, 'storm');
    assert.equal(storm.source, 'rule');
    assert.equal((await event(10, 3, 'host', 'reinforce')).duplicate, true);
    const results = await Promise.all([event(11, 3, 'host', 'close'), event(11, 3, 'host', 'close')]);

    assert.equal(results.filter((r) => r.cue === 'finish').length, 1);
    const final = await call('status');

    assert.equal(final.seq, 11);
    assert.equal(final.finished, true);
    await assert.rejects(event(12, 3, 'p1', 'inspect'), /Checkpoint/);
    assert.equal(requests, 4);
    console.info('Three simulated days passed. Mock timeout fallback in %d ms. Stop, replay, validation and concurrent delivery passed.', fallback.elapsedMs);
} finally {
    server.closeAllConnections();
    server.close();
    rmSync(cwd, { recursive: true, force: true });
}
