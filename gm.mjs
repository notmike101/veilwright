import { Buffer } from 'node:buffer';
import { mkdirSync } from 'node:fs';
import { isIPv4 } from 'node:net';
import process from 'node:process';
import { DatabaseSync } from 'node:sqlite';

/**
 * @typedef {{seq: number, day: number, actor: 'host'|'p1'|'p2', action: 'inspect'|'bypass'|'other'|'close'|'reinforce'}} RehearsalEvent
 */

/**
 * @typedef {{seq: number, day: number, inspections: number, bypasses: number, finished: boolean, stopped: boolean}} Checkpoint
 */

/**
 * @typedef {{seq: number, duplicate: true}} Duplicate
 */

/**
 * @typedef {{seq: number, cue: string, text: string, source: string, state: Checkpoint}} Decision
 */

/**
 * @typedef {[('observe'|'wait'), string]} Hint
 */

const cues = {
    inspect: 'The test panel lights up. Both paths are still open.',
    return: 'The panel still works. You can also use the way around it that you found earlier.',
    bypass: 'You found a way around. The panel stays untouched.',
    observe: 'You can take a closer look, or leave it alone.',
    wait: 'Take your time. The room is quiet.',
    storm: 'Veilwright Storm',
    checkpoint: 'Session saved. We can pick up here next time.',
    finish: 'The rehearsal is complete.',
};

/**
 * Choose between two authored hints without sharing player input.
 *
 * @returns {Promise<Hint>} Cue label and decision source.
 */
async function hint() {
    const url = process.env.VEIL_MODEL_URL;
    const model = process.env.VEIL_MODEL;

    if (!url && !model) {
        return ['observe', 'offline'];
    }

    if (!model || !/^http:\/\/[\d.]+:\d{1,5}$/.test(url)) {
        throw new Error('Expected a local IPv4 HTTP origin and model');
    }

    const { hostname } = new URL(url);

    if (!isIPv4(hostname) || !/^(127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(hostname)) {
        throw new Error('Only loopback or private LAN inference is allowed');
    }

    try {
        const response = await fetch(`${url}/v1/chat/completions`, {
            method: 'POST', redirect: 'error', signal: AbortSignal.timeout(1_500),
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                model, max_tokens: 8, temperature: 0, stream: false,
                messages: [{ role: 'user', content: 'A test player hesitates. Reply with exactly one hint label: observe or wait.' }],
            }),
        });

        if (!response.ok) {
            await response.body?.cancel();

            return ['observe', 'http-error'];
        }

        const chunks = [];
        let size = 0;

        for await (const chunk of response.body) {
            size += chunk.length;

            if (size > 16_384) {
                return ['observe', 'invalid'];
            }

            chunks.push(chunk);
        }

        const value = JSON.parse(Buffer.concat(chunks).toString()).choices[0].message.content.trim();

        if (['observe', 'wait'].includes(value)) {
            return [value, 'model'];
        }

        return ['observe', 'invalid'];
    } catch (error) {
        return ['observe', error.name === 'TimeoutError' ? 'timeout' : 'unavailable'];
    }
}

/**
 * Validate a single CLI event and the actions allowed for its actor.
 *
 * @param {string} raw - Serialized event.
 * @returns {RehearsalEvent} Validated event before sequence checks.
 */
function readEvent(raw) {
    if (!raw || raw.length > 256) {
        throw new Error('Expected one small event');
    }

    const event = JSON.parse(raw);

    if (!event || Object.keys(event).sort().join() !== 'action,actor,day,seq'
        || !Number.isSafeInteger(event.seq) || event.seq < 1
        || ![1, 2, 3].includes(event.day)
        || !(['close', 'reinforce'].includes(event.action)
            ? event.actor === 'host'
            : ['inspect', 'bypass', 'other'].includes(event.action) && ['p1', 'p2'].includes(event.actor))) {
        throw new Error('Invalid rehearsal event');
    }

    return event;
}

/**
 * Apply a control command or commit one event to the rehearsal history.
 *
 * @param {DatabaseSync} db - Open rehearsal database.
 * @param {string} command - CLI verb.
 * @param {string} [raw] - Serialized input for the event command.
 * @returns {Promise<Checkpoint|Decision|Duplicate>} Current state or event receipt.
 */
async function run(db, command, raw) {
    db.exec(`CREATE TABLE IF NOT EXISTS rehearsal (
    seq INTEGER PRIMARY KEY, day INTEGER, actor TEXT, action TEXT, cue TEXT, source TEXT);
    CREATE TABLE IF NOT EXISTS control (stopped INTEGER PRIMARY KEY);`);
    /**
     * Derive session progress directly from committed facts.
     *
     * @returns {Checkpoint} Current counts and control flags.
     */
    const status = () => {
        const row = db.prepare(`SELECT coalesce(max(seq),0) AS seq,
      1 + count(*) FILTER (WHERE action='close') AS day,
      count(*) FILTER (WHERE action='inspect') AS inspections,
      count(*) FILTER (WHERE action='bypass') AS bypasses FROM rehearsal`).get();

        const stopped = Boolean(db.prepare('SELECT stopped FROM control').get());

        return { ...row, day: Math.min(row.day, 3), finished: row.day > 3, stopped };
    };

    if (command === 'stop') {
        db.exec('INSERT OR IGNORE INTO control VALUES (1)');
    }

    if (command === 'resume') {
        db.exec('DELETE FROM control');
    }

    if (['stop', 'resume', 'status'].includes(command)) {
        return status();
    }

    if (command !== 'event') {
        throw new Error('Use event, status, stop or resume');
    }

    const { seq, day, actor, action } = readEvent(raw);

    /**
     * Reject stopped, conflicting or out-of-order requests.
     *
     * @returns {Duplicate|undefined} A receipt only for an exact replay.
     */
    function check() {
        const current = status();

        if (current.stopped) {
            throw new Error('GM stopped');
        }

        if (seq <= current.seq) {
            const prior = db.prepare('SELECT * FROM rehearsal WHERE seq=?').get(seq);

            if (prior?.day === day && prior.actor === actor && prior.action === action) {
                return { seq, duplicate: true };
            }

            throw new Error('Conflicting history');
        }

        if (current.finished || seq !== current.seq + 1 || day !== current.day) {
            throw new Error('Checkpoint mismatch');
        }
    }

    const duplicate = check();

    if (duplicate) {
        return duplicate;
    }

    let cue = action;
    let source = 'rule';

    if (action === 'other') {
        [cue, source] = await hint();
    }

    if (action === 'reinforce') {
        cue = 'storm';
    }

    if (action === 'close') {
        cue = day === 3 ? 'finish' : 'checkpoint';
    }

    // Recheck after inference so a stop or a concurrent writer wins before we emit.
    db.exec('BEGIN IMMEDIATE');
    const raced = check();

    if (raced) {
        return raced;
    }

    if (action === 'inspect' && status().bypasses) {
        cue = 'return';
    }

    db.prepare('INSERT INTO rehearsal VALUES (?,?,?,?,?,?)').run(seq, day, actor, action, cue, source);
    const state = status();

    db.exec('COMMIT');

    return { seq, cue, text: cues[cue], source, state };
}

const started = performance.now();

try {
    mkdirSync('.local', { recursive: true });
    const db = new DatabaseSync('.local/rehearsal.sqlite', { timeout: 2_000 });

    try {
        const result = await run(db, process.argv[2], process.argv[3]);

        console.info(JSON.stringify({ ...result, elapsedMs: Math.round(performance.now() - started) }));
    } finally {
        db.close();
    }
} catch (error) {
    console.error(error instanceof SyntaxError ? 'Invalid event JSON' : error.message);
    process.exitCode = 1;
}
