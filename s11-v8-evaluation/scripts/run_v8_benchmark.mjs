#!/usr/bin/env node
/**
 * Portable benchmark runner for elab2ARC Prompt v8 (Fast / Automatic / Thorough).
 *
 * Writes raw `<out-dir>/<model>__<mode>/<caseId>/llm.json` outputs (including telemetry/report
 * diagnostics). Generating published `isa.assay.xlsx` workbooks, `run_metadata.json`, and
 * scrubbed distributions requires elab2ARC workbook conversion (`conversion-metadata.js`)
 * and metadata stripping (see `docs/REPRODUCE.md`).
 *
 * Requires a local clone of https://github.com/nfdi4plants/elab2arc with `tests/unit/node_modules/jsdom`
 * installed, plus provider API keys supplied strictly via environment variables:
 *   - MINIMAX_API_KEY (for --provider minimaxi)
 *   - TOGETHER_API_KEY (for --provider together)
 *   - OPENAI_API_KEY (optional for --provider custom or --provider omlx)
 *   - DataPLANT community endpoint (--provider dataplan) requires no local key (150k tok/day per IP).
 *
 * Example:
 *   node scripts/run_v8_benchmark.mjs --elab2arc-dir /path/to/elab2arc --mode automatic --provider dataplan
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const EVAL_DIR = path.resolve(SCRIPT_DIR, '..');
const REPO_ROOT = path.resolve(EVAL_DIR, '..');

function parseArgs(argv) {
  const opts = {
    elab2arcDir: '',
    mode: 'automatic',
    provider: 'dataplan',
    model: 'MiniMax-M3.1-Flash',
    endpoint: '',
    cases: 'phage,biolector034,sdy1,pux782,ux511,glucose',
    outDir: path.join(EVAL_DIR, 'results', 'rerun_outputs'),
  };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--elab2arc-dir' && v) { opts.elab2arcDir = path.resolve(v); i++; }
    else if (k === '--mode' && v) { opts.mode = v; i++; }
    else if (k === '--provider' && v) { opts.provider = v; i++; }
    else if (k === '--model' && v) { opts.model = v; i++; }
    else if (k === '--endpoint' && v) { opts.endpoint = v; i++; }
    else if (k === '--cases' && v) { opts.cases = v; i++; }
    else if (k === '--out-dir' && v) { opts.outDir = path.resolve(v); i++; }
    else if (k === '--help' || k === '-h') { opts.help = true; }
  }
  return opts;
}

const CASE_CATALOG = {
  phage: {
    id: 'phage',
    label: '#85318 Phage Seq.',
    assayId: 'EXP001_BAS33_bacteriophage_sequencing',
    md: path.join(REPO_ROOT, 's11-manual-annotation', 'datasets', 'protocol_inputs', 'phage.md'),
  },
  biolector034: {
    id: 'biolector034',
    label: '#73918 BioLector-034',
    assayId: '2026-03-06-BioLector-034_Pima1_Malt_-Glc',
    md: path.join(REPO_ROOT, 's11-manual-annotation', 'datasets', 'protocol_inputs', 'biolector034.md'),
  },
  sdy1: {
    id: 'sdy1',
    label: '#51585 SDY1 Pheno.',
    assayId: '2025-01-28-SDY1-phenotyping-SSD1',
    md: path.join(REPO_ROOT, 's11-manual-annotation', 'datasets', 'protocol_inputs', 'sdy1.md'),
  },
  pux782: {
    id: 'pux782',
    label: '#71968 pUX782-787',
    assayId: '2026-02-02-Generation-of-pUX782-787',
    md: path.join(REPO_ROOT, 's11-manual-annotation', 'datasets', 'protocol_inputs', 'pux782.md'),
  },
  ux511: {
    id: 'ux511',
    label: '#72729 UX511-523',
    assayId: '2026-02-16-Generation-of-UX511-523',
    md: path.join(REPO_ROOT, 's11-manual-annotation', 'datasets', 'protocol_inputs', 'ux511.md'),
  },
  glucose: {
    id: 'glucose',
    label: '#70 Glucose/CCCP',
    assayId: '2025-08-27-EXP_008-Glucose-and-CCCP-treatment-in-E_coli',
    md: path.join(EVAL_DIR, 'datasets', 'protocol_inputs', 'glucose.md'),
  },
};

function resolveApiKey(provider) {
  if (provider === 'minimaxi') return process.env.MINIMAX_API_KEY || '';
  if (provider === 'together') return process.env.TOGETHER_API_KEY || '';
  if (provider === 'custom' || provider === 'omlx') return process.env.OPENAI_API_KEY || '';
  return '';
}

async function runCase(caseCfg, opts, JSDOM, sources) {
  const dom = new JSDOM('<!doctype html><html><body></body></html>', {
    runScripts: 'outside-only',
    url: 'https://nfdi4plants.org/elab2arc/',
  });
  const w = dom.window;
  w.console = { log() {}, info() {}, debug() {}, warn: () => {}, error: console.error };
  w.fetch = globalThis.fetch;
  w.TextEncoder = TextEncoder;
  w.TextDecoder = TextDecoder;
  w.AbortController = AbortController;
  w.AbortSignal = AbortSignal;
  w.Headers = Headers;
  w.Request = Request;
  w.Response = Response;
  w.providerConsentGiven = () => true;

  const isCustomRoute = opts.provider === 'minimaxi' || opts.provider === 'omlx' || opts.provider === 'custom';
  w.localStorage.setItem('llmApiProvider', isCustomRoute ? 'custom' : opts.provider);
  if (opts.provider === 'minimaxi') {
    w.localStorage.setItem('llmCustomEndpoint', opts.endpoint || 'https://api.minimaxi.com/v1/chat/completions');
    w.localStorage.setItem('llmCustomModel', opts.model);
    const key = resolveApiKey('minimaxi');
    if (!key) throw new Error('MINIMAX_API_KEY env var is required for --provider minimaxi');
    w.localStorage.setItem('llmCustomApiKey', key);
  } else if (opts.provider === 'omlx') {
    w.localStorage.setItem('llmCustomEndpoint', opts.endpoint || 'http://127.0.0.1:8082/v1/chat/completions');
    w.localStorage.setItem('llmCustomModel', opts.model);
    const key = resolveApiKey('omlx');
    if (key) w.localStorage.setItem('llmCustomApiKey', key);
  } else if (opts.provider === 'custom') {
    if (!opts.endpoint) throw new Error('--endpoint is required for --provider custom');
    w.localStorage.setItem('llmCustomEndpoint', opts.endpoint);
    w.localStorage.setItem('llmCustomModel', opts.model);
    const key = resolveApiKey('custom');
    if (key) w.localStorage.setItem('llmCustomApiKey', key);
  } else {
    w.localStorage.setItem('togetherAIModel', opts.model);
    const key = resolveApiKey(opts.provider);
    if (opts.provider === 'together' && !key) throw new Error('TOGETHER_API_KEY env var is required');
    if (opts.provider === 'together') w.localStorage.setItem('togetherAIApiKey', key);
  }

  w.eval(sources.llm);
  w.eval(sources.agent);
  w.eval(sources.meta);

  const origChat = w.Elab2ArcLLM.chatCompletion;
  w.Elab2ArcLLM.chatCompletion = (p = {}) => origChat({
    ...p,
    streamIdleTimeoutMs: 2147483647,
    maxTurnWallMs: 2147483647,
    maxStreamTotalChars: 20000000,
  });
  const origTogether = w.Elab2ArcLLM.callTogetherAI;
  w.Elab2ArcLLM.callTogetherAI = (txt, useTest = false, md = {}, o = {}) => origTogether(
    txt, useTest, md,
    { ...o, streamIdleTimeoutMs: 2147483647, maxStreamWallMs: 2147483647, maxStreamTotalChars: 20000000 }
  );

  const mdText = fs.readFileSync(caseCfg.md, 'utf8');
  const t0 = Date.now();
  let llmData = null;
  let report = null;

  if (opts.mode === 'fast') {
    llmData = await w.Elab2ArcLLM.callTogetherAI(mdText, false, {
      assayId: caseCfg.assayId,
      protocolFilename: path.basename(caseCfg.md),
      protocolPath: `protocols/${path.basename(caseCfg.md)}`,
    });
  } else {
    const res = await w.Elab2ArcAgent.runExtractionAgent({
      protocolText: mdText,
      metadata: {
        assayId: caseCfg.assayId,
        title: caseCfg.label,
        protocolFilename: path.basename(caseCfg.md),
        protocolPath: `protocols/${path.basename(caseCfg.md)}`,
      },
      forceToolLoop: opts.mode === 'thorough',
      maxTurns: opts.mode === 'thorough' ? 8 : undefined,
    });
    llmData = res?.llmData || null;
    report = res?.report || null;
  }

  const runTag = `${opts.model.toLowerCase().replace(/[^a-z0-9._-]+/g, '_')}__${opts.mode}`;
  const outDir = path.join(opts.outDir, runTag, caseCfg.id);
  fs.mkdirSync(outDir, { recursive: true });
  const durationSec = Number(((Date.now() - t0) / 1000).toFixed(2));
  fs.writeFileSync(path.join(outDir, 'llm.json'), JSON.stringify({
    caseId: caseCfg.id,
    label: caseCfg.label,
    mode: opts.mode,
    model: opts.model,
    durationSec,
    telemetry: w.Elab2ArcLLM.getLastCallTelemetry(),
    report,
    llmData,
  }, null, 2));
  console.log(`[DONE] ${caseCfg.id} (${opts.mode}, ${opts.model}) in ${durationSec}s -> ${outDir}/llm.json`);
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help || !opts.elab2arcDir) {
    console.log('Usage: node scripts/run_v8_benchmark.mjs --elab2arc-dir <path/to/elab2arc> [--mode fast|automatic|thorough] [--provider dataplan|minimaxi|together|omlx|custom] [--model MiniMax-M3.1-Flash] [--endpoint <url>] [--cases phage,biolector034,...]');
    process.exit(opts.help ? 0 : 2);
  }
  const allowedModes = new Set(['fast', 'automatic', 'thorough']);
  const allowedProviders = new Set(['dataplan', 'minimaxi', 'together', 'omlx', 'custom']);
  if (!allowedModes.has(opts.mode)) throw new Error(`Unsupported --mode: ${opts.mode}`);
  if (!allowedProviders.has(opts.provider)) throw new Error(`Unsupported --provider: ${opts.provider}`);
  const require = createRequire(import.meta.url);
  const jsdomPath = path.join(opts.elab2arcDir, 'tests', 'unit', 'node_modules', 'jsdom');
  const { JSDOM } = require(jsdomPath);
  const sources = {
    llm: fs.readFileSync(path.join(opts.elab2arcDir, 'js', 'modules', 'llm-service20260504.js'), 'utf8'),
    agent: fs.readFileSync(path.join(opts.elab2arcDir, 'js', 'modules', 'arc-agent-20261202.js'), 'utf8'),
    meta: fs.readFileSync(path.join(opts.elab2arcDir, 'js', 'modules', 'conversion-metadata.js'), 'utf8'),
  };
  const selected = opts.cases.split(',').map((s) => s.trim()).filter(Boolean);
  for (const cid of selected) {
    if (!CASE_CATALOG[cid]) throw new Error(`Unknown case ID: ${cid}`);
    await runCase(CASE_CATALOG[cid], opts, JSDOM, sources);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
