import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2).map((p) => resolve(p));

assert.equal(args.length, 5, 'Supply Divine, before, after, storm and the native re-save');
const [divine, before, after, storm, saved] = args;
const cwd = mkdtempSync(join(tmpdir(), 'veilwright-probe-'));
const output = join(cwd, '.local', 'GMScenes.lsf');
/**
 * Launch the offline probe against detached snapshots.
 *
 * @param {string} last - Campaign after the host action.
 * @param {string} preset - Weather reference directory.
 * @returns {string} JSON staging receipt.
 */
const run = (last, preset) => execFileSync(process.execPath,
    [join(import.meta.dirname, '..', 'probe.mjs'), divine, before, last, preset],
    { cwd, timeout: 45_000, stdio: 'pipe', encoding: 'utf8' });

/**
 * Independently decode a saved resource for comparison.
 *
 * @param {string} input - Native file path.
 * @param {string} name - Temporary output label.
 * @returns {import('../probe.mjs').Regions} Decoded region tree.
 */
function decode(input, name) {
    const dest = join(cwd, `${name}.lsj`);

    execFileSync(divine, ['-g', 'dos2de', '-a', 'convert-resource', '-s', input, '-d', dest],
        { cwd, timeout: 5_000, windowsHide: true });

    return JSON.parse(readFileSync(dest)).save.regions;
}

try {
    assert.throws(() => run(before, storm), /one retained NPC/);
    assert.throws(() => run(after, after), /only in atmosphere/);
    assert.throws(() => run(storm, after), /Scene changed/);
    assert.equal(existsSync(output), false);
    const result = JSON.parse(run(after, storm));

    assert.equal(result.staged, true);
    assert.equal(result.cue, 'storm');
    assert.throws(() => run(after, storm), /already exists/);
    const scene = decode(output, 'output');
    const actual = decode(join(saved, 'GMScenes.lsf'), 'saved');

    assert.deepEqual(actual, scene);
    const { ID, GameMasterSceneName } = scene.GameMasterScenes.GameMasterScene[0];

    assert.equal(GameMasterSceneName.value, 'Veilwright Storm');
    /**
     * Read character IDs in deterministic order.
     *
     * @param {string} folder - Copied campaign directory.
     * @param {string} name - Temporary output label.
     * @returns {string[]} Sorted IDs for this scene.
     */
    const actors = (folder, name) => decode(join(folder, 'LevelCache', `${ID.value}.lsf`), name)
        .Characters.CharacterFactory[0].Creators[0].Creator.map((c) => c.UUID.value).sort();

    assert.deepEqual(actors(saved, 'saved-actors'), actors(after, 'actors'));
    console.info('Rejected unchanged NPCs, missing preset, scene drift and replay. Native re-save matched scene and both NPCs.');
    console.info(JSON.stringify(result));
} finally {
    rmSync(cwd, { recursive: true, force: true });
}
