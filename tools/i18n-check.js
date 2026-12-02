#!/usr/bin/env node
/**
 * Localization guard.
 *
 * configPage.js translates the static markup by matching the English copy in
 * configPage.html (copy-as-key). Nothing fails at runtime when a sentence is
 * reworded, so this check makes the drift loud in CI:
 *
 *   1. STRINGS['en-US'] and STRINGS['zh-CN'] must have identical key sets.
 *   2. Every user-visible string in configPage.html must be translated, unless
 *      it is a brand name / number that must stay as-is.
 *
 * Usage: node tools/i18n-check.js
 */

'use strict';

const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const jsPath = path.join(root, 'Configuration', 'configPage.js');
const htmlPath = path.join(root, 'Configuration', 'configPage.html');

// Brand names, identifiers and placeholders that are intentionally identical
// in every language.
const NOT_TRANSLATABLE = new Set([
    'OMDb:',
    'MDBList:',
    'OMDb API',
    'MDBList API',
    'datasets.imdbws.com'
]);

const problems = [];

function block(source, startMark, endMark) {
    const start = source.indexOf(startMark);
    if (start < 0) throw new Error('Cannot find "' + startMark + '" in configPage.js');
    const end = source.indexOf(endMark, start);
    if (end < 0) throw new Error('Cannot find the end of "' + startMark + '" in configPage.js');
    return source.slice(start, end + endMark.length);
}

const js = fs.readFileSync(jsPath, 'utf8');
const html = fs.readFileSync(htmlPath, 'utf8');

// 1. Locale tables
const sandbox = { exports: {} };
const code = block(js, 'var STRINGS = {', '\n    };')
    + '\n' + block(js, 'var STATIC_ZH = {', '\n    };')
    + '\nmodule.exports = { STRINGS, STATIC_ZH };';
new Function('module', 'exports', code)(sandbox, sandbox.exports);
const { STRINGS, STATIC_ZH } = sandbox.exports;

const en = Object.keys(STRINGS['en-US'] || {});
const zh = Object.keys(STRINGS['zh-CN'] || {});
en.filter(function (key) { return !(key in STRINGS['zh-CN']); })
    .forEach(function (key) { problems.push('STRINGS: missing zh-CN translation for "' + key + '"'); });
zh.filter(function (key) { return !(key in STRINGS['en-US']); })
    .forEach(function (key) { problems.push('STRINGS: zh-CN key "' + key + '" has no en-US entry'); });

// 2. Static markup
const markup = html
    .replace(/<style[\s\S]*?<\/style>/g, '')
    .replace(/<script[\s\S]*?<\/script>/g, '');

const texts = new Set();
const textRe = />([^<>]+)</g;
let match;
while ((match = textRe.exec(markup))) {
    const text = match[1].trim();
    if (text) texts.add(text);
}

texts.forEach(function (text) {
    if (STATIC_ZH[text] !== undefined) return;
    if (NOT_TRANSLATABLE.has(text)) return;
    if (!/[A-Za-z]/.test(text)) return; // numbers, "—", "--:--", "0%"
    problems.push('STATIC_ZH: no translation for HTML text ' + JSON.stringify(text));
});

const attrRe = /(?:placeholder|aria-label|data-title)="([^"]+)"/g;
while ((match = attrRe.exec(markup))) {
    const value = match[1];
    if (STATIC_ZH[value] !== undefined) continue;
    if (NOT_TRANSLATABLE.has(value)) continue;
    problems.push('STATIC_ZH: no translation for HTML attribute ' + JSON.stringify(value));
}

if (problems.length) {
    console.error('i18n check failed with ' + problems.length + ' issue(s):');
    problems.forEach(function (problem) { console.error('  - ' + problem); });
    process.exit(1);
}

console.log('i18n check passed: ' + en.length + ' keys per locale, '
    + Object.keys(STATIC_ZH).length + ' static strings, ' + texts.size + ' markup nodes covered.');
