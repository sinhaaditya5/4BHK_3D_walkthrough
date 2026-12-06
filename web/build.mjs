// Bundles the source into ONE self-contained ../site/index.html (Three.js inlined).
// OUT=/some/file.html node build.mjs  writes somewhere else (e.g. to compare builds).
// Usage:  npm install three@0.170.0 esbuild   (in this folder)   then   node build.mjs
//   or    DEPS=/path/to/node_modules node build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = dirname(fileURLToPath(import.meta.url));
const deps = process.env.DEPS || join(here, 'node_modules');
const require = createRequire(import.meta.url);
const esbuild = require(join(deps, 'esbuild'));
const res = await esbuild.build({
  entryPoints: [join(here, 'main.js')], bundle: true, format: 'iife', minify: true, write: false,
  target: ['es2019', 'safari13'], nodePaths: [deps], legalComments: 'none', logLevel: 'warning',
});
const js = res.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const tpl = readFileSync(join(here, 'index.template.html'), 'utf8');
const html = tpl.split('/*__BUNDLE__*/').join(js);
const out = process.env.OUT || join(here, '..', 'site', 'index.html');
writeFileSync(out, html);
console.log('wrote', out, (html.length / 1024).toFixed(0) + ' KB');
