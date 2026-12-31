import js from '@notmike101/eslint-config-js';
import jsdoc from '@notmike101/eslint-config-jsdoc';

export default [{ ignores: ['.local/'] }, ...js, ...jsdoc];
