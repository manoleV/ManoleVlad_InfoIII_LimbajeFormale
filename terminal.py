#!/usr/bin/env python3
# ─────────────────────────────────────────
#  MINILANG  |  Web Terminal
#  Run:  python terminal.py
#  Open: http://localhost:8888
# ─────────────────────────────────────────
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from lexer       import tokenize
from parser      import Parser
from semantic    import Semantic, SemanticError
from interpreter import Interpreter

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>MiniLang</title>
<style>
:root{--bg:#0e1117;--surf:#161b22;--surf2:#1c2128;--border:#30363d;--border2:#444c56;--text:#e6edf3;--muted:#7d8590;--green:#3fb950;--blue:#58a6ff;--red:#f85149;--purple:#bc8cff}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:var(--bg);color:var(--text);font-family:'SF Mono','Fira Code','Courier New',monospace;display:flex;align-items:center;justify-content:center;padding:24px}
.app{width:100%;max-width:920px;border:1px solid var(--border);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.titlebar{background:var(--surf2);border-bottom:1px solid var(--border);padding:11px 16px;display:flex;align-items:center;gap:8px;user-select:none}
.dots{display:flex;gap:6px}
.dot{width:12px;height:12px;border-radius:50%}
.dr{background:#ff5f57}.dy{background:#febc2e}.dg{background:#28c840}
.title-text{margin:0 auto;font-size:13px;color:var(--muted)}
.badge{font-size:11px;padding:2px 9px;background:#1f3a2a;color:var(--green);border:1px solid #2d5a3d;border-radius:20px}
.main{display:flex;height:510px}
.editor-side{width:44%;border-right:1px solid var(--border);display:flex;flex-direction:column}
.panel-top{background:var(--surf2);border-bottom:1px solid var(--border);padding:6px 14px;font-size:11px;color:var(--muted);display:flex;justify-content:space-between}
.panel-top em{color:var(--blue);font-style:normal}
textarea{flex:1;background:var(--surf);color:var(--text);border:none;outline:none;padding:14px 16px;font-family:inherit;font-size:13.5px;line-height:1.75;resize:none;tab-size:4}
textarea::placeholder{color:var(--muted);opacity:.6}
.editor-bar{background:var(--surf2);border-top:1px solid var(--border);padding:9px 14px;display:flex;gap:8px;align-items:center}
.btn{border:none;border-radius:6px;padding:6px 14px;font-family:inherit;font-size:12px;cursor:pointer;transition:opacity .1s,transform .1s}
.btn:active{transform:scale(.97)}
.btn-run{background:#238636;color:#fff;font-weight:600}
.btn-run:hover{background:#2ea043}
.btn-ghost{background:transparent;color:var(--muted);border:1px solid var(--border)}
.btn-ghost:hover{color:var(--text);border-color:var(--border2)}
.hint{font-size:11px;color:var(--muted);margin-left:auto}
.term-side{flex:1;display:flex;flex-direction:column}
.term-out{flex:1;overflow-y:auto;padding:14px 16px;font-size:13px;line-height:1.75;background:var(--bg)}
.term-out::-webkit-scrollbar{width:5px}
.term-out::-webkit-scrollbar-thumb{background:var(--border2);border-radius:3px}
.ln{display:flex;gap:8px}
.pr{color:var(--green);flex-shrink:0}.pr2{color:var(--muted);flex-shrink:0}
.c-out{color:var(--blue)}.c-err{color:var(--red)}.c-info{color:var(--muted)}.c-code{color:var(--text)}
.vars-bar{background:var(--surf2);border-top:1px solid var(--border);padding:7px 14px;font-size:11.5px;color:var(--muted);display:flex;gap:8px;flex-wrap:wrap;align-items:center;min-height:34px}
.pill{background:var(--surf);border:1px solid var(--border);border-radius:4px;padding:1px 8px;font-size:11.5px;color:var(--purple)}
.pill span{color:var(--muted)}
.examples-bar{background:var(--surf2);border-top:1px solid var(--border);padding:9px 16px;display:flex;gap:7px;align-items:center;flex-wrap:wrap}
.ex-label{font-size:11px;color:var(--muted)}
.ex-btn{font-size:11px;background:var(--surf);color:var(--blue);border:1px solid var(--border);border-radius:4px;padding:3px 10px;cursor:pointer;font-family:inherit}
.ex-btn:hover{border-color:var(--blue)}
</style>
</head>
<body>
<div class="app">
  <div class="titlebar">
    <div class="dots"><div class="dot dr"></div><div class="dot dy"></div><div class="dot dg"></div></div>
    <span class="title-text">MiniLang Terminal</span>
    <span class="badge">v1.0</span>
  </div>
  <div class="main">
    <div class="editor-side">
      <div class="panel-top">editor <em>program.ml</em></div>
      <textarea id="code" spellcheck="false" placeholder="// write MiniLang here&#10;int x = 10;&#10;print(x);"></textarea>
      <div class="editor-bar">
        <button class="btn btn-run" onclick="run()">&#9654; Run</button>
        <button class="btn btn-ghost" onclick="clearOut()">Clear</button>
        <button class="btn btn-ghost" onclick="resetVars()">Reset vars</button>
        <span class="hint">shift+enter</span>
      </div>
    </div>
    <div class="term-side">
      <div class="panel-top">output</div>
      <div class="term-out" id="term">
        <div class="ln"><span class="c-info">MiniLang interpreter ready.</span></div>
        <div class="ln"><span class="c-info">Variables persist between runs.</span></div>
        <div class="ln"><span class="c-info">────────────────────────────────</span></div>
      </div>
      <div class="vars-bar"><span>vars:</span><span id="vars" style="color:var(--muted)">none</span></div>
    </div>
  </div>
  <div class="examples-bar">
    <span class="ex-label">examples:</span>
    <button class="ex-btn" onclick="load('hello')">hello world</button>
    <button class="ex-btn" onclick="load('types')">data types</button>
    <button class="ex-btn" onclick="load('loop')">while loop</button>
    <button class="ex-btn" onclick="load('cond')">conditions</button>
    <button class="ex-btn" onclick="load('fizz')">fizzbuzz</button>
  </div>
</div>
<script>
const EXAMPLES={
  hello:`// Hello MiniLang!\nint x = 42;\nprint(x);`,
  types:`// int, float, bool\nint   a = 10;\nfloat b = 3.14;\nbool  c = true;\nprint(a);\nprint(a + a);`,
  loop:`// Count 1 to 5\nint i = 1;\nwhile (i <= 5) {\n    print(i);\n    i = i + 1;\n}`,
  cond:`int x = 15;\nif (x > 10) {\n    print(1);\n}\nif (x == 15) {\n    print(99);\n}\nif (x < 5) {\n    print(0);\n}`,
  fizz:`int n = 1;\nwhile (n <= 15) {\n    if (n % 15 == 0) { print(333); }\n    if (n % 3 == 0) { if (n % 15 != 0) { print(100); } }\n    if (n % 5 == 0) { if (n % 15 != 0) { print(200); } }\n    if (n % 3 != 0) { if (n % 5 != 0) { print(n); } }\n    n = n + 1;\n}`
};
const term=document.getElementById('term'),codeEl=document.getElementById('code'),varsEl=document.getElementById('vars');
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
function addLine(text,cls){const d=document.createElement('div');d.className='ln';d.innerHTML=`<span class="${cls}">${esc(text)}</span>`;term.appendChild(d);term.scrollTop=term.scrollHeight}
function echoCode(src){src.split('\n').forEach((line,i)=>{if(i===src.split('\n').length-1&&line.trim()==='')return;const d=document.createElement('div');d.className='ln';d.innerHTML=i===0?`<span class="pr">&gt;&gt;&gt;</span><span class="c-code"> ${esc(line)}</span>`:`<span class="pr2">...</span><span class="c-code"> ${esc(line)}</span>`;term.appendChild(d)});term.scrollTop=term.scrollHeight}
function setVars(v){const e=Object.entries(v);varsEl.innerHTML=e.length?e.map(([k,val])=>`<span class="pill">${esc(k)}<span> = </span>${esc(val)}</span>`).join(''):'<span style="color:var(--muted)">none</span>'}
async function run(){const src=codeEl.value.trim();if(!src)return;echoCode(src);const res=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:src})});const data=await res.json();if(data.error)addLine('Error: '+data.error,'c-err');else if(data.output.length)data.output.forEach(l=>addLine(l,'c-out'));else addLine('(no output)','c-info');setVars(data.vars||{})}
function clearOut(){term.innerHTML='<div class="ln"><span class="c-info">Cleared.</span></div>'}
async function resetVars(){await fetch('/reset',{method:'POST'});addLine('Variables reset.','c-info');setVars({})}
function load(k){codeEl.value=EXAMPLES[k];codeEl.focus()}
codeEl.addEventListener('keydown',e=>{
  if(e.key==='Enter'&&e.shiftKey){e.preventDefault();run()}
  if(e.key==='Tab'){e.preventDefault();const s=codeEl.selectionStart;codeEl.value=codeEl.value.slice(0,s)+'    '+codeEl.value.slice(codeEl.selectionEnd);codeEl.selectionStart=codeEl.selectionEnd=s+4}
});
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    interp = Interpreter()
    def log_message(self, *a): pass

    def do_GET(self):
        self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers()
        self.wfile.write(HTML.encode())

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))))
        if self.path == '/reset':
            Handler.interp = Interpreter(); self._json({'ok':True}); return
        result = {'output':[],'vars':{},'error':None}
        try:
            tokens = tokenize(body.get('code',''))
            ast    = Parser(tokens).parse()
            Semantic().check(ast)
            Handler.interp.run(ast)
            result['output'] = Handler.interp.output[:]
            Handler.interp.output.clear()
            result['vars'] = {k:str(v) for k,v in Handler.interp.vars.items()}
        except (SyntaxError, SemanticError, RuntimeError) as e:
            result['error'] = str(e)
        self._json(result)

    def _json(self, data):
        p = json.dumps(data).encode()
        self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',len(p)); self.end_headers(); self.wfile.write(p)

if __name__ == '__main__':
    port = 8888
    print(f"MiniLang Terminal  ->  http://localhost:{port}")
    print("Ctrl+C to stop.")
    HTTPServer(('', port), Handler).serve_forever()
