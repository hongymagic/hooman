import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { spawnSync } from 'node:child_process'
import { test } from 'node:test'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { hosts, skills } from '../cli/hosts.mjs'

const source = fileURLToPath(new URL('../', import.meta.url))

function fixture(t) {
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'hooman-installer-'))
  t.after(() => fs.rmSync(work, { recursive: true, force: true }))
  const bundle = path.join(work, 'bundle')
  const project = path.join(work, 'project')
  const home = path.join(work, 'home')
  for (const dir of [bundle, project, home]) fs.mkdirSync(dir)
  fs.cpSync(path.join(source, 'cli'), path.join(bundle, 'cli'), { recursive: true })
  fs.copyFileSync(path.join(source, 'package.json'), path.join(bundle, 'package.json'))
  for (const name of skills) {
    const folder = path.join(bundle, 'skills', name)
    fs.mkdirSync(folder, { recursive: true })
    fs.writeFileSync(path.join(folder, 'SKILL.md'), `---\nname: ${name}\ndescription: Use ${name} for this task.\n---\n`)
  }
  const run = (args, expected = 0) => {
    const result = spawnSync(process.execPath, [path.join(bundle, 'cli', 'hooman.mjs'), ...args], {
      cwd: project, env: { ...process.env, HOME: home, USERPROFILE: home }, encoding: 'utf8'
    })
    assert.equal(result.status, expected, [args.join(' '), result.stdout, result.stderr].join('\n'))
    return result.stdout + result.stderr
  }
  return { work, bundle, project, home, run }
}

test('scoped install, update and removal preserve user files and exact instruction bytes', t => {
  const { run, project, bundle } = fixture(t)
  const options = ['--host', 'claude', '--project', project]
  const entry = path.join(project, 'CLAUDE.md')
  const before = '\uFEFF# My instructions\r\n\r\nKeep my final line'
  fs.writeFileSync(entry, before)
  run(['install', ...options, '--skill', 'human-writing', '--instructions'])
  const target = path.join(project, '.claude', 'skills')
  assert.deepEqual(fs.readdirSync(target).sort(), ['hooman', 'human-writing'])
  const added = fs.readFileSync(entry, 'utf8')
  assert.ok(added.startsWith('\uFEFF<!-- hooman:'))
  assert.ok(added.endsWith(before.slice(1)))
  assert.match(added, /code comments/)
  run(['install', ...options, '--skill', 'human-writing', '--instructions'])
  assert.equal(fs.readFileSync(entry, 'utf8'), added)
  const extra = path.join(target, 'human-writing', 'mine.txt')
  fs.writeFileSync(extra, 'mine')
  fs.appendFileSync(path.join(bundle, 'skills', 'human-writing', 'SKILL.md'), 'Updated.\n')
  run(['update', ...options])
  assert.match(fs.readFileSync(path.join(target, 'human-writing', 'SKILL.md'), 'utf8'), /Updated/)
  const version = fs.readFileSync(path.join(source, 'VERSION'), 'utf8').trim()
  const writingStatus = run(['status', ...options]).split('\n').find(line => line.startsWith('human-writing '))
  assert.equal(writingStatus?.trimEnd(), `human-writing installed ${version}`)
  run(['remove', ...options, '--skill', 'hooman'], 1)
  run(['remove', ...options])
  assert.deepEqual(fs.readdirSync(path.join(target, 'human-writing')), ['mine.txt'])
  assert.equal(fs.readFileSync(extra, 'utf8'), 'mine')
  assert.equal(fs.readFileSync(entry, 'utf8'), before)
  run(['remove', ...options])
})

test('unmanaged or changed files stop a batch before any skill is replaced', t => {
  const { project, bundle, run } = fixture(t)
  const options = ['--host', 'codex']
  const folder = path.join(project, '.agents', 'skills')
  fs.mkdirSync(path.join(folder, 'hooman-ui'), { recursive: true })
  run(['install', ...options, '--skill', 'hooman-ui'], 1)
  assert.ok(!fs.existsSync(path.join(folder, 'hooman')))
  run(['install', ...options, '--skill', 'hooman-comments'])
  const core = path.join(folder, 'hooman', 'SKILL.md')
  const initial = fs.readFileSync(core)
  fs.appendFileSync(path.join(folder, 'hooman-comments', 'SKILL.md'), 'Local change.\n')
  fs.appendFileSync(path.join(bundle, 'skills', 'hooman', 'SKILL.md'), 'New source.\n')
  assert.match(run(['update', ...options], 1), /Locally changed/)
  assert.deepEqual(fs.readFileSync(core), initial)
  assert.match(run(['status', ...options]), /hooman-comments modified/)
  run(['remove', ...options], 1)
  assert.ok(fs.existsSync(core))
})

test('Codex and Claude can share an existing AGENTS.md and remove their own pointers', t => {
  const { project, run } = fixture(t)
  const entry = path.join(project, 'AGENTS.md')
  fs.writeFileSync(entry, 'Run the package checks.\n')
  for (const host of ['codex', 'claude']) run(['install', '--host', host, '--skill', 'hooman', '--instructions'])
  assert.ok(!fs.existsSync(path.join(project, 'CLAUDE.md')))
  assert.match(fs.readFileSync(entry, 'utf8'), /\.claude\/skills\/hooman/)
  fs.writeFileSync(path.join(project, 'CLAUDE.md'), '@AGENTS.md\n')
  run(['remove', '--host', 'claude'])
  assert.doesNotMatch(fs.readFileSync(entry, 'utf8'), /\.claude\/skills\/hooman/)
  assert.match(fs.readFileSync(entry, 'utf8'), /\.agents\/skills\/hooman/)
  run(['remove', '--host', 'codex'])
  assert.equal(fs.readFileSync(entry, 'utf8'), 'Run the package checks.\n')
  assert.equal(fs.readFileSync(path.join(project, 'CLAUDE.md'), 'utf8'), '@AGENTS.md\n')
})

test('remove restores an absent or empty instruction file to its original state', t => {
  for (const initiallyAbsent of [true, false]) {
    for (const order of [['codex', 'claude'], ['claude', 'codex']]) {
      const { project, run } = fixture(t)
      const entry = path.join(project, 'AGENTS.md')
      if (!initiallyAbsent) fs.writeFileSync(entry, '')
      for (const host of ['codex', 'claude']) {
        run(['install', '--host', host, '--skill', 'hooman', '--instructions'])
        run(['update', '--host', host])
      }
      for (const host of order) run(['remove', '--host', host])
      assert.equal(fs.existsSync(entry), !initiallyAbsent)
      if (!initiallyAbsent) assert.equal(fs.readFileSync(entry, 'utf8'), '')
    }
  }
})

test('an instruction file created by Hooman survives removal when the user adds text', t => {
  const { project, run } = fixture(t)
  const entry = path.join(project, 'AGENTS.md')
  const notes = 'Keep our project conventions.'
  for (const host of ['codex', 'claude']) run(['install', '--host', host, '--skill', 'hooman', '--instructions'])
  fs.appendFileSync(entry, notes)
  for (const host of ['codex', 'claude']) run(['remove', '--host', host])
  assert.equal(fs.readFileSync(entry, 'utf8'), notes)
})

test('updates protect new local files that collide with incoming files', t => {
  const { project, bundle, run } = fixture(t)
  run(['install', '--host', 'codex', '--skill', 'hooman'])
  const installed = path.join(project, '.agents', 'skills', 'hooman', 'new.txt')
  fs.writeFileSync(installed, 'mine')
  fs.writeFileSync(path.join(bundle, 'skills', 'hooman', 'new.txt'), 'upstream')
  run(['update', '--host', 'codex'], 1)
  assert.equal(fs.readFileSync(installed, 'utf8'), 'mine')
})

test('user scope, provider resources and secondary discovery use the same inventory', async t => {
  const { bundle, home, run } = fixture(t)
  run(['install', '--host', 'pi', '--global', '--skill', 'hooman-ui'])
  assert.deepEqual(fs.readdirSync(path.join(home, '.pi', 'agent', 'skills')).sort(), ['hooman', 'hooman-ui'])
  const providerModule = await import(pathToFileURL(path.join(bundle, 'cli', 'dsh', 'index.mjs')))
  let provider
  providerModule.apply({ skills: { registerProvider(fn) { provider = fn() } } })
  const discovered = await provider.list()
  assert.deepEqual(discovered.map(entry => entry.name), skills)
  for (const entry of discovered) {
    const result = await provider.get(entry)
    assert.equal(result.content, fs.readFileSync(path.join(entry.resourceBase.path, 'SKILL.md'), 'utf8'))
  }
  assert.equal(Object.keys(hosts).length, 17)
  const pkg = JSON.parse(fs.readFileSync(path.join(source, 'package.json')))
  for (const host of ['cursor', 'qoder', 'kimi']) {
    const manifest = JSON.parse(fs.readFileSync(path.join(source, '.' + host + '-plugin', 'plugin.json')))
    assert.equal(manifest.version, pkg.version)
    assert.equal(manifest.skills, './skills/')
  }
  for (const resource of [pkg.bin.hooman, pkg.exports['./dsh'], pkg.dsh.bundle.patch, pkg.cline.plugins[0].paths[0]]) {
    assert.ok(fs.statSync(path.join(source, resource)).isFile())
  }
})

test('a link in the destination or instruction path is untouched', { skip: process.platform === 'win32' && 'Symlink creation can require Windows privileges' }, t => {
  const { project, home, run } = fixture(t)
  fs.symlinkSync(home, path.join(project, '.claude'), 'dir')
  run(['install', '--host', 'claude'], 1)
  assert.deepEqual(fs.readdirSync(home), [])
  const outside = path.join(home, 'notes')
  fs.writeFileSync(outside, 'keep this')
  fs.symlinkSync(outside, path.join(project, 'AGENTS.md'))
  run(['install', '--host', 'codex', '--instructions'], 1)
  assert.equal(fs.readFileSync(outside, 'utf8'), 'keep this')
  assert.ok(!fs.existsSync(path.join(project, '.agents', 'skills', 'hooman')))
  const target = path.join(project, '.agents', 'skills')
  fs.mkdirSync(target, { recursive: true })
  fs.symlinkSync(home, path.join(target, 'human-writing'), 'dir')
  run(['install', '--host', 'codex', '--skill', 'hooman-mobile'])
  run(['remove', '--host', 'codex'])
  assert.ok(fs.lstatSync(path.join(target, 'human-writing')).isSymbolicLink())
})
