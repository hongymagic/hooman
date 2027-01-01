// Several hosts discover the same project directory. Installing there once serves them all.
const shared = '.agents/skills'
export const hosts = {
  amp: { project: shared, global: '.config/agents/skills' },
  antigravity: { project: shared, global: '.gemini/config/skills' },
  claude: { project: '.claude/skills', instructions: 'CLAUDE.md' },
  cline: { project: '.cline/skills' },
  codex: { project: shared },
  copilot: { project: shared },
  cursor: { project: '.cursor/skills' },
  deepseek: { project: shared },
  gemini: { project: '.gemini/skills', instructions: 'GEMINI.md' },
  grok: { project: '.grok/skills' },
  hermes: { project: '.hermes/skills' },
  kilo: { project: shared },
  kimi: { project: shared },
  muse: { project: shared },
  opencode: { project: '.opencode/skills', global: '.config/opencode/skills' },
  pi: { project: '.pi/skills', global: '.pi/agent/skills' },
  qoder: { project: '.qoder/skills' },
  qwen: { project: '.qwen/skills', global: shared, instructions: 'QWEN.md' }
}

export const skills = [
  'hooman', 'human-writing', 'hooman-accessibility', 'hooman-comments',
  'hooman-mobile', 'hooman-thinking', 'hooman-ui', 'hooman-visual'
]
