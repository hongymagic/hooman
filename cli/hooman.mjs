#!/usr/bin/env node
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { hosts, skills } from './hosts.mjs'

const bundle = fileURLToPath(new URL('../', import.meta.url))
const { version } = JSON.parse(fs.readFileSync(path.join(bundle, 'package.json'), 'utf8'))
const receiptName = '.hooman-install.json'

const help = `Usage: hooman <install|status|update|remove> --host NAME [--project DIR | --global]
              [--skill NAME ...] [--instructions]

The default project is the current directory. Install includes all ${skills.length} skills by
default and adds the hooman router to a selection. Update and remove operate on
installed skills. --instructions adds a short project instruction on install.
Updates read the checkout or package containing this command.

Hosts: ${Object.keys(hosts).join(', ')}
Skills: ${skills.join(', ')}`

function stat(file) {
  return fs.lstatSync(file, { throwIfNoEntry: false })
}

function directory(file) {
  const info = stat(file)
  if (info && !info.isDirectory()) throw new Error('Expected a directory: ' + file)
  return Boolean(info)
}

function skillDirectory(root, relative, create) {
  let dir = root
  for (const segment of relative.split('/')) {
    dir = path.join(dir, segment)
    if (!directory(dir) && create) fs.mkdirSync(dir)
  }
  return dir
}

function filesUnder(root, bundled = false) {
  const files = new Map()
  function visit(folder, prefix) {
    for (const entry of fs.readdirSync(folder, { withFileTypes: true })) {
      const name = prefix + entry.name
      if (bundled && (entry.name === '__pycache__' || entry.name.endsWith('.pyc'))) continue
      if (bundled && entry.name.startsWith('.')) throw new Error('Unexpected hidden skill resource: ' + name)
      const file = path.join(folder, entry.name)
      if (entry.isDirectory()) visit(file, name + '/')
      else if (entry.isFile()) {
        if (bundled && !entry.name.startsWith('LICENSE') && !/\.(?:md|py|txt|ya?ml|json)$/.test(entry.name)) {
          throw new Error('Unexpected bundled skill resource: ' + name)
        }
        files.set(name, createHash('sha256').update(fs.readFileSync(file)).digest('hex'))
      } else throw new Error('Unexpected link or special file: ' + file)
    }
  }
  visit(root, '')
  return files
}

function state(target, skill) {
  const targetInfo = stat(target)
  if (!targetInfo) return { status: 'absent' }
  if (!targetInfo.isDirectory()) return { status: 'unmanaged' }
  const file = path.join(target, receiptName)
  const info = stat(file)
  if (!info) return { status: 'unmanaged' }
  if (!info.isFile()) throw new Error('Invalid installation receipt: ' + file)
  const receipt = JSON.parse(fs.readFileSync(file, 'utf8'))
  if (receipt.format !== 1 || receipt.skill !== skill || typeof receipt.version !== 'string'
      || !receipt.files || Array.isArray(receipt.files) || typeof receipt.files !== 'object'
      || !Object.hasOwn(receipt.files, 'SKILL.md')) throw new Error('Invalid installation receipt: ' + file)
  const actual = filesUnder(target)
  const tracked = Object.entries(receipt.files)
  for (const [name, digest] of tracked) {
    if (name === receiptName || name.split('/').some(part => !/^[\w.-]+$/.test(part) || part === '.' || part === '..')
        || typeof digest !== 'string' || !/^[0-9a-f]{64}$/.test(digest)) throw new Error('Invalid entry in ' + file)
  }
  const modified = tracked.find(([name, digest]) => actual.get(name) !== digest)
  return { status: modified ? 'modified' : 'installed', receipt, actual, changed: modified?.[0] }
}

function prepare(stage, skill, target, old, command, instruction) {
  if (old.status === 'modified') throw new Error('Locally changed file: ' + path.join(target, old.changed))
  if (old.status === 'unmanaged') throw new Error('Unmanaged skill directory: ' + target)
  const source = path.join(bundle, 'skills', skill)
  const replacement = path.join(stage, 'new-' + skill)
  if (old.receipt) fs.cpSync(target, replacement, { recursive: true, preserveTimestamps: true })
  else fs.mkdirSync(replacement)
  if (old.receipt) {
    for (const name of Object.keys(old.receipt.files)) {
      const file = path.join(replacement, name)
      fs.unlinkSync(file)
      for (let dir = path.dirname(file); dir !== replacement && fs.readdirSync(dir).length === 0; dir = path.dirname(dir)) {
        fs.rmdirSync(dir)
      }
    }
    fs.unlinkSync(path.join(replacement, receiptName))
  }
  if (command !== 'remove') {
    if (!directory(source)) throw new Error('Missing bundled skill: ' + source)
    const files = filesUnder(source, true)
    if (!files.has('SKILL.md') || files.has(receiptName)) throw new Error('Invalid bundled skill: ' + source)
    for (const name of files.keys()) {
      const file = path.join(replacement, name)
      fs.mkdirSync(path.dirname(file), { recursive: true })
      fs.copyFileSync(path.join(source, name), file, fs.constants.COPYFILE_EXCL)
    }
    const receipt = { format: 1, skill, version, files: Object.fromEntries(files) }
    if (skill === 'hooman' && instruction) receipt.instruction = instruction
    fs.writeFileSync(path.join(replacement, receiptName), JSON.stringify(receipt, null, 2) + '\n', { flag: 'wx' })
  }
  return fs.readdirSync(replacement).length ? replacement : null
}

function instructionFile(root, host) {
  if (host === hosts.codex) {
    const override = stat(path.join(root, 'AGENTS.override.md'))
    if (override && !override.isDirectory()) return 'AGENTS.override.md'
  }
  if (host === hosts.claude) {
    // Claude's default project discovery skips AGENTS.md if any Claude file is present.
    const exists = name => Boolean(stat(path.join(root, name)))
    if (exists('CLAUDE.md')) return 'CLAUDE.md'
    if (exists('.claude/CLAUDE.md')) return '.claude/CLAUDE.md'
    if (exists('CLAUDE.local.md')) return 'CLAUDE.md'
    if (exists('AGENTS.md')) return 'AGENTS.md'
    if (exists('.claude/AGENTS.md')) return '.claude/AGENTS.md'
  }
  return host.instructions ?? 'AGENTS.md'
}

function planPointer(file, relative, operation, created) {
  const info = stat(file)
  if (info && !info.isFile()) throw new Error('Expected a regular instruction file: ' + file)
  const bytes = info ? fs.readFileSync(file) : Buffer.alloc(0)
  const before = bytes.toString('utf8')
  if (!bytes.equals(Buffer.from(before))) throw new Error('Expected UTF-8 text: ' + file)
  const eol = before.includes('\r\n') ? '\r\n' : '\n'
  const marker = `<!-- hooman: ${relative} -->`
  const block = (text, end = '<!-- /hooman -->') => [marker, text, end, '', ''].join(eol)
  // Each host records the file's origin in its own block, so removal order is irrelevant.
  const createdMarker = '<!-- /hooman: created instruction file -->'
  const topics = 'decision support, writing, interfaces or code comments'
  const router = `\`${relative}/hooman/SKILL.md\``
  const current = `For ${topics}, use the matching installed Hooman skill. For work spanning several skills, read ${router}.`
  const previous = scope => `For ${scope}, read ${router} and follow the relevant skill.`
  const legacy = block(previous('writing or interface work'))
  const known = [current, previous(topics), previous('writing, interfaces or code comments')]
  const installed = known.flatMap(text => [block(text), block(text, createdMarker)])
    .concat(legacy).find(candidate => before.includes(candidate))
  if (before.includes(marker) && (!installed || before.indexOf(marker) !== before.lastIndexOf(marker))) {
    throw new Error('Locally changed Hooman pointer: ' + file)
  }
  const createdByHooman = before.includes(createdMarker) || (installed === legacy && created)
  let after = before
  if (operation === 'add') {
    const replacement = !info || createdByHooman ? block(current, createdMarker) : block(current)
    if (installed) after = before.replace(installed, replacement)
    else {
      const bom = before.startsWith('\uFEFF') ? '\uFEFF' : ''
      after = bom + replacement + before.slice(bom.length)
    }
  } else if (installed) {
    after = before.replace(installed, '')
  }
  const deleteFile = !after && createdByHooman
  return after === before ? null : { file, after, mode: info?.mode, deleteFile }
}

function transaction(root, relative, host, command, requested, instructions, global) {
  const targetRoot = skillDirectory(root, relative, false)
  const selected = command === 'install' && requested.length ? [...new Set(['hooman', ...requested])] : requested
  const names = selected.length ? selected : skills
  const states = new Map(names.map(name => [name, state(path.join(targetRoot, name), name)]))
  if (command === 'status') {
    for (const name of names) {
      const s = states.get(name)
      console.log(name, s.status, s.receipt?.version ?? '', s.changed ?? '')
    }
    return
  }

  const chosen = names.filter(name => {
    const old = states.get(name)
    if (!requested.length && command !== 'install') return Boolean(old.receipt)
    return command === 'install' || old.status !== 'absent'
  })
  const hasReceipt = name => {
    const dir = path.join(targetRoot, name)
    return stat(dir)?.isDirectory() && stat(path.join(dir, receiptName))?.isFile()
  }
  if (command === 'remove' && chosen.includes('hooman') && skills.some(name => !chosen.includes(name) && hasReceipt(name))) {
    throw new Error('Other installed Hooman skills still use the router. Remove those skills first or remove the suite.')
  }
  let instruction = states.get('hooman')?.receipt?.instruction
  const allowed = [host.instructions ?? 'AGENTS.md']
  if (relative === hosts.codex.project) allowed.push('AGENTS.override.md')
  if (host === hosts.claude) allowed.push('AGENTS.md', '.claude/CLAUDE.md', '.claude/AGENTS.md')
  if (instruction && (!allowed.includes(instruction.name)
      || typeof instruction.created !== 'boolean')) throw new Error('Invalid instruction file in installation receipt.')
  if (instructions && !instruction) {
    const name = instructionFile(root, host)
    instruction = { name, created: !stat(path.join(root, name)) }
  }
  const removePointer = command === 'remove' && chosen.includes('hooman')
  const pointer = !global && instruction && (instructions || removePointer)
    ? planPointer(path.join(root, instruction.name), relative, removePointer ? 'remove' : 'add', instruction.created)
    : null
  if (!chosen.length && !pointer) return
  skillDirectory(root, relative, true)
  const stage = fs.mkdtempSync(path.join(targetRoot, '.hooman-stage-'))
  const applied = []
  let cleanStage = true
  try {
    const changes = []
    for (const name of chosen) {
      const target = path.join(targetRoot, name)
      const old = states.get(name)
      const replacement = prepare(stage, name, target, old, command, instruction)
      changes.push({ target, replacement, backup: old.receipt ? path.join(stage, 'old-' + name) : null })
    }
    if (pointer) {
      const replacement = pointer.deleteFile ? null : path.join(stage, 'instructions')
      if (replacement) fs.writeFileSync(replacement, pointer.after, { mode: pointer.mode ?? 0o666 })
      changes.push({ target: pointer.file, replacement, backup: pointer.mode ? path.join(stage, 'old-instructions') : null })
    }
    for (const change of changes) {
      if (change.backup) fs.renameSync(change.target, change.backup)
      applied.push(change)
      if (change.replacement) fs.renameSync(change.replacement, change.target)
    }
    for (const name of chosen) console.log(command, path.join(targetRoot, name))
  } catch (error) {
    try {
      for (const change of applied.reverse()) {
        if (change.replacement && !stat(change.replacement)) fs.renameSync(change.target, change.replacement)
        if (change.backup) fs.renameSync(change.backup, change.target)
      }
    } catch (rollbackError) {
      cleanStage = false
      throw new Error('Recovery files retained in ' + stage + ': ' + rollbackError.message, { cause: error })
    }
    throw error
  } finally {
    if (cleanStage) fs.rmSync(stage, { recursive: true })
  }
}

function main() {
  const { positionals, values } = parseArgs({ allowPositionals: true, options: {
    host: { type: 'string' }, project: { type: 'string' }, global: { type: 'boolean' },
    skill: { type: 'string', multiple: true, default: [] }, instructions: { type: 'boolean' },
    version: { type: 'boolean' }, help: { type: 'boolean', short: 'h' }
  } })
  if (values.help || (!process.argv[2])) return console.log(help)
  if (values.version) return console.log(version)
  const [command] = positionals
  if (!['install', 'status', 'update', 'remove'].includes(command) || positionals.length !== 1) throw new Error(help)
  if (!Object.hasOwn(hosts, values.host ?? '')) throw new Error('Select a host with --host. See --help.')
  if (values.project !== undefined && values.global) throw new Error('Select one scope: --project DIR or --global.')
  if (values.instructions && (values.global || command !== 'install')) throw new Error('--instructions belongs to a project install.')
  for (const name of values.skill) if (!skills.includes(name)) throw new Error('Unknown skill: ' + name)
  const base = path.resolve(values.global ? os.homedir() : (values.project ?? '.'))
  if (!directory(base)) throw new Error('Missing project directory: ' + base)
  const root = fs.realpathSync(base)
  if (values.instructions && root === fs.realpathSync(os.homedir())) throw new Error('Choose a project below the home directory for --instructions.')
  const rootSkills = path.join(bundle, 'skills')
  if (root === rootSkills || root.startsWith(rootSkills + path.sep)) throw new Error('Select a project outside the bundled skills.')
  const host = hosts[values.host]
  const relative = (values.global && host.global) || host.project
  const run = () => transaction(root, relative, host, command, [...new Set(values.skill)], values.instructions, values.global)
  if (command === 'status') return run()
  const lock = path.join(root, '.hooman-install.lock')
  fs.mkdirSync(lock)
  try { run() } finally { fs.rmdirSync(lock) }
}

try { main() } catch (error) {
  console.error('hooman: ' + error.message)
  process.exitCode = 1
}
