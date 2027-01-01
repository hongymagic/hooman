import { spawn, spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const script = fileURLToPath(new URL('../skills/hooman-accessibility/scripts/contrast.py', import.meta.url))
const candidates = process.platform === 'win32' ? [['python'], ['py', '-3'], ['python3']] : [['python3'], ['python']]
const interpreter = candidates.find(([command, ...flags]) =>
  spawnSync(command, [...flags, '-c', 'import sys; sys.exit(sys.version_info < (3, 12))'], {
    stdio: 'ignore', timeout: 5000
  }).status === 0
)
if (!interpreter) {
  console.error('Hooman contrast requires Python 3.12 or later on PATH.')
  process.exit(1)
}
const [command, ...flags] = interpreter
const child = spawn(command, [...flags, script, '--mcp'], { stdio: 'inherit' })
process.on('SIGTERM', () => child.kill('SIGTERM'))
child.once('error', (error) => {
  console.error(error.message)
  process.exitCode = 1
})
child.once('exit', (status) => { process.exitCode = status ?? 1 })
