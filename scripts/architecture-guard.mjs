import { readdirSync, statSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const root = process.cwd();
const maxLines = 420;
const ignored = new Set(['node_modules', '.git', 'dist', '__pycache__', '.pytest_cache']);
const checkedExtensions = new Set(['.py', '.tsx', '.ts', '.css', '.mjs']);
const failures = [];

function ext(name) {
  const index = name.lastIndexOf('.');
  return index >= 0 ? name.slice(index) : '';
}

function walk(dir) {
  for (const name of readdirSync(dir)) {
    if (ignored.has(name)) continue;
    const path = join(dir, name);
    const stat = statSync(path);
    if (stat.isDirectory()) walk(path);
    if (stat.isFile() && checkedExtensions.has(ext(name))) {
      const lines = readFileSync(path, 'utf8').split(/\r?\n/).length;
      if (lines > maxLines) failures.push(`${relative(root, path)} has ${lines} lines`);
    }
  }
}

walk(root);

if (failures.length) {
  console.error('Architecture guard failed:');
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`Architecture guard passed. No checked source file exceeds ${maxLines} lines.`);
