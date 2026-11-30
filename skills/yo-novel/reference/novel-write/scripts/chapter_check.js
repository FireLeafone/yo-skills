#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const USAGE = 'Usage: node chapter_check.js --file FILE [--outline FILE] [--min-chars N --max-chars N] [--plain]\n';
const EXIT_CODES = {
  ready: 0,
  review_required: 0,
  needs_decision: 0,
  blocked: 1,
  invalid: 2,
  tool_unavailable: 3,
};
const REQUIRED_SCRIPTS = [
  'check-ai-patterns.js',
  'check-degeneration.js',
  'check-outline-copy.js',
  'normalize-punctuation.js',
  'style-whitelist.js',
];

class InputError extends Error {}

function parseArgs(argv) {
  const args = { file: null, outline: null, minChars: 3000, maxChars: 5000, plain: false, help: false };
  const readValue = (token, index, flag) => {
    if (token.startsWith(`${flag}=`)) return { value: token.slice(flag.length + 1), index };
    if (index + 1 >= argv.length) throw new InputError(`${flag} requires a value`);
    return { value: argv[index + 1], index: index + 1 };
  };
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (token === '--help' || token === '-h') {
      args.help = true;
    } else if (token === '--plain') {
      args.plain = true;
    } else if (token === '--file' || token.startsWith('--file=')) {
      const read = readValue(token, i, '--file');
      args.file = read.value;
      i = read.index;
    } else if (token === '--outline' || token.startsWith('--outline=')) {
      const read = readValue(token, i, '--outline');
      args.outline = read.value;
      i = read.index;
    } else if (token === '--min-chars' || token.startsWith('--min-chars=')) {
      const read = readValue(token, i, '--min-chars');
      args.minChars = Number(read.value);
      i = read.index;
    } else if (token === '--max-chars' || token.startsWith('--max-chars=')) {
      const read = readValue(token, i, '--max-chars');
      args.maxChars = Number(read.value);
      i = read.index;
    } else {
      throw new InputError(`unrecognized argument: ${token}`);
    }
  }
  if (args.help) return args;
  if (!args.file) throw new InputError('missing required --file');
  if (!Number.isSafeInteger(args.minChars) || !Number.isSafeInteger(args.maxChars) || args.minChars < 1 || args.maxChars < args.minChars) {
    throw new InputError('--min-chars and --max-chars must be positive integers with min <= max');
  }
  return args;
}

function readUtf8(filePath) {
  try {
    const stat = fs.statSync(filePath);
    if (!stat.isFile()) throw new InputError(`not a file: ${filePath}`);
    const raw = fs.readFileSync(filePath);
    return new TextDecoder('utf-8', { fatal: true }).decode(raw).replace(/^\ufeff/, '');
  } catch (err) {
    if (err instanceof InputError) throw err;
    throw new InputError(`unable to read ${filePath}: ${err.message}`);
  }
}

function visibleWordcount(text) {
  const body = text
    .replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '')
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/^#{1,6}\s+.*$/gm, '');
  const chinese = body.match(/[\u4e00-\u9fff]/g) || [];
  const words = body.match(/[A-Za-z]+/g) || [];
  return chinese.length + words.length;
}

function runScript(name, args) {
  const script = path.join(__dirname, name);
  const completed = spawnSync(process.execPath, [script, ...args], {
    encoding: 'utf8',
    windowsHide: true,
    maxBuffer: 16 * 1024 * 1024,
  });
  if (completed.error) {
    return { toolError: `${name}: ${completed.error.message}` };
  }
  return { completed };
}

function parseFindings(completed, name) {
  if (![0, 1].includes(completed.status)) {
    return { toolError: `${name} exited ${completed.status}: ${(completed.stderr || '').trim()}` };
  }
  try {
    const value = JSON.parse(completed.stdout || '{}');
    if (!Array.isArray(value.findings)) throw new Error('missing findings array');
    return { findings: value.findings.map((row) => ({ source: name, ...row })) };
  } catch (err) {
    return { toolError: `${name} returned invalid JSON: ${err.message}` };
  }
}

function evaluateQuality(file, outline) {
  const blocking = [];
  const reviewRequired = [];
  const advisories = [];
  const toolErrors = [];
  let outlineCopy = { skipped: true, reason: 'outline_not_provided' };

  for (const name of ['check-degeneration.js', 'check-ai-patterns.js']) {
    const args = name === 'check-ai-patterns.js'
      ? ['--check', '--json', '--mode=long', '--fail-on=blocking', file]
      : ['--check', '--json', '--fail-on=blocking', file];
    const { completed, toolError } = runScript(name, args);
    if (toolError) {
      toolErrors.push(toolError);
      continue;
    }
    const parsed = parseFindings(completed, name);
    if (parsed.toolError) {
      toolErrors.push(parsed.toolError);
      continue;
    }
    for (const finding of parsed.findings) {
      if (finding.severity === 'blocking') blocking.push(finding);
      else if (finding.severity === 'review_required') reviewRequired.push({ rule_id: finding.type, ...finding });
      else advisories.push(finding);
    }
  }

  const punctuation = runScript('normalize-punctuation.js', ['--check', '--mode=long', file]);
  if (punctuation.toolError) {
    toolErrors.push(punctuation.toolError);
  } else if (punctuation.completed.status === 1) {
    const message = (punctuation.completed.stdout || punctuation.completed.stderr || '').trim();
    blocking.push({ source: 'normalize-punctuation.js', type: 'PUNCTUATION_NOT_NORMALIZED', message });
  } else if (punctuation.completed.status !== 0) {
    toolErrors.push(`normalize-punctuation.js exited ${punctuation.completed.status}: ${(punctuation.completed.stderr || '').trim()}`);
  }

  if (outline) {
    const copied = runScript('check-outline-copy.js', ['--json', '--outline', outline, file]);
    if (copied.toolError) {
      toolErrors.push(copied.toolError);
    } else if (![0, 1].includes(copied.completed.status)) {
      toolErrors.push(`check-outline-copy.js exited ${copied.completed.status}: ${(copied.completed.stderr || '').trim()}`);
    } else {
      try {
        const report = JSON.parse(copied.completed.stdout || '{}');
        const result = Array.isArray(report.files) ? report.files[0] : null;
        if (!result) throw new Error('missing files[0]');
        outlineCopy = result;
        for (const hit of result.hits || []) {
          advisories.push({
            source: 'check-outline-copy.js',
            type: 'OUTLINE_COPY_REVIEW',
            review: 'semantic',
            message: `与细纲连续重合 ${hit.len} 字：${hit.frag}`,
          });
        }
      } catch (err) {
        toolErrors.push(`check-outline-copy.js returned invalid JSON: ${err.message}`);
      }
    }
  }

  return {
    status: toolErrors.length ? 'unavailable' : blocking.length ? 'fail' : reviewRequired.length ? 'review_required' : 'pass',
    blocking_findings: blocking,
    review_required_items: reviewRequired,
    advisories,
    tool_errors: toolErrors,
    outline_copy: outlineCopy,
  };
}

function finalStatus(length, quality) {
  if (quality.status === 'unavailable') return 'tool_unavailable';
  if (quality.status === 'fail') return 'blocked';
  if (quality.status === 'review_required') return 'review_required';
  return length.status === 'within' ? 'ready' : 'needs_decision';
}

function actionsFor(status, length) {
  if (status === 'ready') return ['save-and-sync-progress'];
  if (status === 'review_required') {
    const actions = ['review-original-text', 'revise-or-keep-with-reason'];
    if (length.status === 'over') actions.push('compress-once');
    if (length.status !== 'within') actions.push('accept-current-length', 'revise-outline-or-target', 'discard');
    return actions;
  }
  if (status === 'blocked') return ['revise-and-recheck', 'stop-after-two-rounds'];
  if (status === 'needs_decision') {
    return length.status === 'over'
      ? ['compress-once', 'accept-current-length', 'revise-outline-or-target', 'discard']
      : ['accept-current-length', 'revise-outline-or-target', 'discard'];
  }
  return ['fix-input-or-runtime', 'keep-draft'];
}

function plainReport(result) {
  const verdicts = {
    ready: '检查通过，可以保存并同步进度。',
    review_required: `没有确定性硬伤，但有 ${result.quality.review_required_items.length} 处风格项需要读原文复核。`,
    needs_decision: '没有确定性硬伤，但字数不在范围内，需要作者决定。',
    blocked: '有必须修复的问题，修复后再检查。',
    invalid: '输入无效，先修正文件或参数。',
    tool_unavailable: '检查工具没有完整运行，本章不能标记完成。',
  };
  const lines = [verdicts[result.status]];
  if (result.length) {
    const { actual, min, max, status } = result.length;
    const suffix = status === 'within' ? '，在范围内' : status === 'under' ? `，低于下限 ${min - actual} 字` : `，高于上限 ${actual - max} 字`;
    lines.push(`可见字数：${actual}（目标 ${min}–${max}${suffix}）。`);
  }
  const groups = [
    ['必须修复', result.quality.blocking_findings],
    ['重点复核', result.quality.review_required_items],
    ['建议查看', result.quality.advisories],
  ];
  for (const [label, findings] of groups) {
    if (!findings.length) continue;
    lines.push(`${label} ${findings.length} 处：`);
    for (const finding of findings.slice(0, 8)) {
      const where = finding.line ? `第 ${finding.line} 行` : '全章';
      lines.push(`- ${where}：${finding.message || finding.type}`);
    }
    if (findings.length > 8) lines.push(`- 另有 ${findings.length - 8} 处，见 JSON 完整结果。`);
  }
  for (const error of result.quality.tool_errors) lines.push(`- 工具错误：${error}`);
  return lines.join('\n');
}

function outputError(message, plain, status = 'invalid') {
  const result = {
    schema: 'novel-write-chapter-check/v1',
    status,
    error: message,
    quality: { blocking_findings: [], review_required_items: [], advisories: [], tool_errors: [] },
    available_actions: ['fix-input-or-runtime', 'keep-draft'],
  };
  if (plain) process.stdout.write(`${plainReport(result)}\n- ${message}\n`);
  else process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
  return EXIT_CODES[status];
}

function main(argv = process.argv.slice(2)) {
  let args;
  try {
    args = parseArgs(argv);
  } catch (err) {
    return outputError(err.message, argv.includes('--plain'));
  }
  if (args.help) {
    process.stdout.write(USAGE);
    return 0;
  }

  const file = path.resolve(args.file);
  const outline = args.outline ? path.resolve(args.outline) : null;
  let text;
  try {
    text = readUtf8(file);
    if (outline) readUtf8(outline);
    if (!text.trim() || visibleWordcount(text) === 0) throw new InputError(`chapter is empty or has no countable prose: ${file}`);
  } catch (err) {
    return outputError(err.message, args.plain);
  }

  const missing = REQUIRED_SCRIPTS.filter((name) => !fs.existsSync(path.join(__dirname, name)));
  if (missing.length) return outputError(`missing required scripts: ${missing.join(', ')}`, args.plain, 'tool_unavailable');

  const actual = visibleWordcount(text);
  const length = {
    metric: 'CJK characters plus English words, excluding headings and HTML comments',
    actual,
    min: args.minChars,
    max: args.maxChars,
    status: actual < args.minChars ? 'under' : actual > args.maxChars ? 'over' : 'within',
  };
  const quality = evaluateQuality(file, outline);
  const status = finalStatus(length, quality);
  const result = {
    schema: 'novel-write-chapter-check/v1',
    status,
    file,
    outline,
    length,
    quality,
    available_actions: actionsFor(status, length),
  };
  if (args.plain) process.stdout.write(`${plainReport(result)}\n`);
  else process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
  return EXIT_CODES[status];
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = { visibleWordcount, parseArgs, finalStatus, main };
