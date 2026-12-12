import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { skills } from '../hosts.mjs'

export const name = 'hooman'
export const inject = ['skills']

function directory(skill) {
  return new URL('../../skills/' + skill + '/', import.meta.url)
}

async function list() {
  return Promise.all(skills.map(async skill => {
    const base = directory(skill)
    const locator = fileURLToPath(new URL('SKILL.md', base))
    const content = await readFile(locator, 'utf8')
    const header = content.split(/^---\s*$/m)[1] ?? ''
    const description = /^description:\s*(.+)$/m.exec(header)?.[1].trim().replace(/^["']|["']$/g, '')
    if (!description) throw new Error('Missing skill description in ' + locator)
    return { name: skill, description, provider: name, source: 'bundled', rank: 600,
      invocation: { userInvocable: true, modelInvocable: true },
      resourceBase: { kind: 'directory', path: fileURLToPath(base) }, locator }
  }))
}

export function apply(ctx) {
  ctx.skills.registerProvider(() => ({
    name, list,
    async get(candidate) {
      if (!skills.includes(candidate.name)) throw new Error('Unknown Hooman skill')
      const content = await readFile(new URL('SKILL.md', directory(candidate.name)), 'utf8')
      return { ...candidate, content }
    }
  }))
}
