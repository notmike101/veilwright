import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { isAbsolute, join, resolve } from 'node:path';
import process from 'node:process';
import { isDeepStrictEqual } from 'node:util';

/**
 * @typedef {{value: string, type: number}} Field
 */

/**
 * @typedef {{ID: Field, BasedOnLevel: Field, GameMasterSceneName: Field, Atmosphere: Field}} Scene
 */

/**
 * @typedef {{Creators: {Creator: {UUID: Field}[]}[], Characters: {Character: {Level: Field}[]}[]}} CharacterFactory
 */

/**
 * @typedef {{GameMasterScenes?: {GameMasterScene: Scene[]}, Characters?: {CharacterFactory: CharacterFactory[]}}} Regions
 */

/**
 * @typedef {{save: {regions: Regions}}} Resource
 */

/**
 * @typedef {{event: import('./gm.mjs').RehearsalEvent, cue: string, title: string, ruleMs: number, elapsedMs: number, staged: true}} StageReceipt
 */

const [divine, before, after, reference] = process.argv.slice(2);
const started = performance.now();
const uuid = /^[\da-f]{8}-(?:[\da-f]{4}-){3}[\da-f]{12}$/i;

/**
 * Compare two detached GM snapshots and stage one verified scene response.
 *
 * @returns {StageReceipt} Local timing and cue details without game identifiers.
 */
function stage() {
    if (!reference || !isAbsolute(divine)) {
        throw new Error('Use probe.mjs ABSOLUTE_DIVINE BEFORE AFTER STORM');
    }

    const output = resolve('.local/GMScenes.lsf');

    if (existsSync(output)) {
        throw new Error('Output already exists. Use a fresh working directory.');
    }

    mkdirSync('.local', { recursive: true });
    const dir = mkdtempSync(resolve('.local/probe-'));

    /**
     * Reject directories and resources larger than this probe accepts.
     *
     * @param {string} input - Resource path.
     * @returns {string} Absolute source path.
     */
    function smallFile(input) {
        const info = statSync(input);

        if (!info.isFile() || info.size > 1_024 * 1_024) {
            throw new Error('Expected a small single-room resource');
        }

        return resolve(input);
    }

    /**
     * Convert one resource under a deadline in the private work directory.
     *
     * @param {string} input - Source path.
     * @param {string} name - Internal output filename with format extension.
     * @returns {string} Converted file path.
     */
    function convert(input, name) {
        const dest = join(dir, name);

        execFileSync(divine, ['-g', 'dos2de', '-a', 'convert-resource', '-s', smallFile(input), '-d', dest],
            { cwd: dir, timeout: 5_000, windowsHide: true, stdio: 'ignore' });

        if (statSync(dest).size > 8 * 1_024 * 1_024) {
            throw new Error('Oversized conversion');
        }

        return dest;
    }

    /**
     * Decode a snapshot through LSLib's JSON representation.
     *
     * @param {string} input - Binary resource path.
     * @param {string} name - Internal diagnostic label.
     * @returns {Resource} Decoded regions before schema checks.
     */
    const read = (input, name) => JSON.parse(readFileSync(convert(input, `${name}.lsj`), 'utf8'));
    const scenes = smallFile(join(after, 'GMScenes.lsf'));

    if (!readFileSync(smallFile(join(before, 'GMScenes.lsf'))).equals(readFileSync(scenes))) {
        throw new Error('Scene changed between captures');
    }

    const expected = read(scenes, 'clear');
    const rows = expected.save.regions.GameMasterScenes.GameMasterScene;
    const scene = rows[0];

    if (rows.length !== 1 || scene.GameMasterSceneName.value !== 'New Level'
        || scene.Atmosphere.value !== '' || !/^GM_\w+$/.test(scene.BasedOnLevel.value)
        || !scene.ID.value.startsWith(`${scene.BasedOnLevel.value}_`)
        || !uuid.test(scene.ID.value.slice(scene.BasedOnLevel.value.length + 1))) {
        throw new Error('Expected one default GM test scene');
    }

    const preset = read(join(reference, 'GMScenes.lsf'), 'preset');
    const weather = preset.save.regions.GameMasterScenes.GameMasterScene[0].Atmosphere;

    scene.Atmosphere.value = weather.value;

    if (!uuid.test(weather.value) || !isDeepStrictEqual(expected, preset)) {
        throw new Error('Reference must differ only in atmosphere');
    }

    /**
     * Check the single-room character records and collect stable identifiers.
     *
     * @param {string} folder - Copied campaign directory.
     * @param {string} name - Capture label.
     * @returns {Set<string>} Unique character identifiers.
     */
    function identities(folder, name) {
        const cache = read(join(folder, 'LevelCache', `${scene.ID.value}.lsf`), name);
        const factories = cache.save.regions.Characters.CharacterFactory;
        const { Creators, Characters } = factories[0];
        const ids = Creators[0].Creator.map((row) => row.UUID.value.toLowerCase());
        const unique = new Set(ids);
        const actors = Characters[0].Character;

        if (factories.length !== 1 || Creators.length !== 1 || Characters.length !== 1
            || unique.size !== ids.length || ids.length !== actors.length || ids.some((id) => !uuid.test(id))
            || actors.some((a) => a.Level.value !== scene.BasedOnLevel.value)) {
            throw new Error('Unexpected character data');
        }

        return unique;
    }

    const first = identities(before, 'before');
    const next = identities(after, 'after');

    if (first.size !== 1 || next.size !== 2 || !first.isSubsetOf(next)) {
        throw new Error('Expected one retained NPC and one addition');
    }

    const event = { seq: 1, day: 1, actor: 'host', action: 'reinforce' };
    const result = JSON.parse(execFileSync(process.execPath,
        [join(import.meta.dirname, 'gm.mjs'), 'event', JSON.stringify(event)],
        { cwd: dir, timeout: 5_000, windowsHide: true }));

    if (result.cue !== 'storm' || result.source !== 'rule' || !/^[ A-Za-z]{1,32}$/.test(result.text)) {
        throw new Error('Expected an authored storm cue');
    }

    // shortcut: exact LSLib XML for an English default scene, use an XML parser for general authoring.
    const xml = readFileSync(convert(scenes, 'clear.lsx'), 'utf8')
        .replace('id="Atmosphere" type="22" value=""', `id="Atmosphere" type="22" value="${weather.value}"`)
        .replace('id="GameMasterSceneName" type="30" value="New Level"',
            `id="GameMasterSceneName" type="30" value="${result.text}"`);

    scene.GameMasterSceneName.value = result.text;
    const source = join(dir, 'response.lsx');

    writeFileSync(source, xml, { flag: 'wx' });
    const candidate = convert(source, 'candidate.lsf');

    if (!isDeepStrictEqual(expected, read(candidate, 'check'))) {
        throw new Error('Round-trip mismatch');
    }

    writeFileSync(output, readFileSync(candidate), { flag: 'wx', flush: true });

    return {
        event, cue: result.cue, title: result.text, ruleMs: result.elapsedMs,
        elapsedMs: Math.round(performance.now() - started), staged: true,
    };
}

try {
    console.info(JSON.stringify(stage()));
} catch (error) {
    console.error(error.message);
    process.exitCode = 1;
}
