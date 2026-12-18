#!/usr/bin/env python3
import json, subprocess, pathlib
html = pathlib.Path(__file__).with_name('index.html').read_text(encoding='utf-8')
code = f"""
async () => {{
  const html = {json.dumps(html, ensure_ascii=False)};
  const workerCode = "export default {{ async fetch() {{ return new Response(" + JSON.stringify(html) + ", {{headers:{{'content-type':'text/html; charset=utf-8','x-robots-tag':'noindex, nofollow','cache-control':'no-store'}}}}); }} }};";
  const form = new FormData();
  form.append('metadata', new Blob([JSON.stringify({{main_module:'worker.js',compatibility_date:'2026-12-18'}})], {{type:'application/json'}}));
  form.append('worker.js', new Blob([workerCode], {{type:'application/javascript+module'}}), 'worker.js');
  const worker = await cloudflare.request({{method:'PUT', path:`/accounts/${{accountId}}/workers/scripts/bars-test`, body:form}});
  const subdomain = await cloudflare.request({{method:'GET', path:`/accounts/${{accountId}}/workers/scripts/bars-test/subdomain`}});
  const apps = await cloudflare.request({{method:'GET', path:`/accounts/${{accountId}}/access/apps`}});
  const app = (apps.result || []).find(x => x.domain === 'bars-test.bars-private.workers.dev');
  return {{worker: worker.result.id, subdomain: subdomain.result, access_app: app ? {{name:app.name, domain:app.domain}} : null, url:'https://bars-test.bars-private.workers.dev/'}};
}}
"""
args = json.dumps({'code': code}, ensure_ascii=False)
result = subprocess.run(['/opt/hatch/bin/cloudflare', 'execute', '--arguments-json', args], text=True, capture_output=True)
print(result.stdout)
print(result.stderr)
raise SystemExit(result.returncode)
