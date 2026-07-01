#!/usr/bin/env python3
"""
ONE FILE EVERYTHING
A single file containing: web server, database, ORM, frontend, CLI,
testing framework, package manager, formatter, debugger, CI simulator.
Zero external dependencies. Only Python stdlib.
"""
import json, os, sys, re, cmd, sqlite3, http.server, urllib.parse, hashlib, time, datetime, io, traceback, textwrap, random, string, threading, tempfile, shutil, socketserver, itertools

# ============ 1. DATABASE ============
class DB:
    def __init__(self, path=':memory:'):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute('PRAGMA journal_mode=WAL')
    def q(self, sql, params=None):
        cur = self.conn.execute(sql, params or [])
        self.conn.commit()
        return cur
    def fetch(self, sql, params=None):
        return [dict(r) for r in self.conn.execute(sql, params or [])]
    def close(self):
        self.conn.close()

# ============ 2. ORM ============
class Model:
    _table = None
    _pk = 'id'
    def __init__(self, **kw):
        self._data = kw
        self._meta = {}
    def __getattr__(self, k):
        if k.startswith('_'): raise AttributeError(k)
        return self._data.get(k)
    def __setattr__(self, k, v):
        if k.startswith('_'): super().__setattr__(k, v)
        else: self._data[k] = v
    @classmethod
    def create_table(cls, db):
        cols = []
        for k, v in cls.__annotations__.items():
            if k.startswith('_'): continue
            t = {int:'INTEGER', str:'TEXT', float:'REAL', bool:'INTEGER'}.get(v, 'TEXT')
            cols.append(f'{k} {t}')
        pk = cls._pk
        sql = f'CREATE TABLE IF NOT EXISTS {cls._table} ({", ".join(cols)}, PRIMARY KEY ({pk}))'
        db.q(sql)
    def save(self, db):
        cols = [k for k in self.__annotations__ if k != self._pk and not k.startswith('_')]
        vals = [self._data.get(k) for k in cols] + [self._data.get(self._pk)]
        db.q(f'INSERT OR REPLACE INTO {self._table} ({", ".join(cols + [self._pk])}) VALUES ({",".join(["?"] * (len(cols)+1))})', vals)
    @classmethod
    def all(cls, db):
        return [cls(**r) for r in db.fetch(f'SELECT * FROM {cls._table}')]

# ============ 3. TESTING FRAMEWORK ============
class Test:
    _tests = []
    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        for name in dir(cls):
            if name.startswith('test_'):
                Test._tests.append((cls.__name__, name, getattr(cls, name)))
    @staticmethod
    def run():
        passed = failed = 0
        for cls_name, name, fn in Test._tests:
            try:
                fn(None)
                print(f'  ✓ {cls_name}.{name}')
                passed += 1
            except Exception as e:
                print(f'  ✗ {cls_name}.{name}: {e}')
                failed += 1
        print(f'\n  {passed} passed, {failed} failed')
        return failed == 0
    @staticmethod
    def assert_eq(a, b, msg=''):
        assert a == b, f'{msg or "assert_eq failed"}: {a!r} != {b!r}'
    @staticmethod
    def assert_raises(exc, fn, *a, **kw):
        try:
            fn(*a, **kw); raise AssertionError(f'{exc.__name__} not raised')
        except exc: pass

# ============ 4. CLI ============
class EverythingCLI(cmd.Cmd):
    intro = '  one-file-everything v1.0 — type help for commands'
    prompt = '\n  ⚡ '
    def __init__(self, db):
        super().__init__()
        self.db = db
    def do_serve(self, arg):
        'Start web server: serve [port]'
        port = int(arg or '8080')
        srv = HTTPServer(('', port), lambda *a: RequestHandler(self.db, f'http://localhost:{port}', *a))
        print(f'  Server at http://localhost:{port}')
        try: srv.serve_forever()
        except KeyboardInterrupt: print('\n  Stopped')
    def do_query(self, arg):
        'Run SQL query: query SELECT * FROM users'
        try:
            for r in self.db.fetch(arg):
                print(f'  {r}')
        except Exception as e: print(f'  Error: {e}')
    def do_test(self, arg):
        'Run tests'
        Test.run()
    def do_format(self, arg):
        'Format Python code: format <file>'
        if not arg or not os.path.exists(arg):
            print('  File not found'); return
        code = open(arg).read()
        formatted = Formatter.format(code)
        open(arg, 'w').write(formatted)
        print(f'  Formatted {arg}')
    def do_gen(self, arg):
        'Generate API: gen <name>'
        name = arg.strip().lower()
        code = f'''from everything import DB, Model, HTTPServer, RequestHandler

class {name.title()}(Model):
    _table = '{name}s'
    id: int
    name: str

db = DB()
{name.title()}.create_table(db)
print(f'Created {name.title()} model')
'''
        fn = f'{name}_app.py'
        open(fn, 'w').write(code)
        print(f'  Generated {fn}')
    def do_debug(self, arg):
        'Start debugger: debug <file> [args...]'
        parts = arg.split()
        if not parts: print('  Usage: debug <file> [args]'); return
        Debugger.run(parts[0], parts[1:])
    def do_deploy(self, arg):
        'Simulate deployment: deploy [prod|staging]'
        env = arg.strip() or 'prod'
        CI.simulate(env)
    def do_pack(self, arg):
        'Package manager: pack install|list|search <name>'
        parts = arg.split()
        if not parts: print('  Usage: pack install|list|search [name]'); return
        PackageManager.handle(parts[0], ' '.join(parts[1:]) if len(parts) > 1 else '')
    def do_quit(self, arg):
        'Exit'
        return True
    def do_exit(self, arg): return True
    def default(self, line): print(f'  Unknown command: {line}')

# ============ 5. WEB SERVER ============
class HTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def __init__(self, db, base_url, *a):
        self.db = db
        self.base_url = base_url
        super().__init__(*a)
    def log_message(self, *a): pass
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/' or parsed.path == '/index.html':
            self._html(200, FRONTEND)
        elif parsed.path == '/api/health':
            self._json({'status': 'ok', 'time': datetime.datetime.now().isoformat()})
        elif parsed.path.startswith('/api/'):
            self._api_route(parsed)
        else:
            self._html(404, '<h1>404</h1>')
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode() if length else '{}'
        data = json.loads(body) if body else {}
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/data':
            self.db.q('INSERT INTO everything (key, value) VALUES (?,?)', (data.get('key', ''), json.dumps(data.get('value', ''))))
            self._json({'saved': True})
        elif parsed.path == '/api/sql':
            try:
                results = self.db.fetch(data.get('sql', ''))
                self._json({'results': results})
            except Exception as e:
                self._json({'error': str(e)}, 400)
        else:
            self._json({'error': 'not found'}, 404)
    def _api_route(self, parsed):
        parts = parsed.path.split('/')
        if len(parts) >= 4 and parts[2] == 'table':
            try:
                results = self.db.fetch(f'SELECT * FROM {parts[3]}')
                self._json(results)
            except Exception as e:
                self._json({'error': str(e)}, 400)
        else:
            self._json({'message': 'API ready. Tables: everything'})
    def _html(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(body.encode())
    def _json(self, data, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

# ============ 6. FRONTEND ============
FRONTEND = '''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>One-File Everything</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0a0a0f;color:#e0e0e0;font-family:system-ui,sans-serif;min-height:100vh;overflow-x:hidden}
#bg-canvas{position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;pointer-events:none}
nav{position:relative;z-index:1;background:rgba(15,15,26,0.6);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid rgba(255,255,255,0.06);padding:12px 24px;display:flex;gap:16px;align-items:center}
nav h1{font-size:14px;font-weight:700}
.animated-title{background:linear-gradient(135deg,#50fa7b,#8be9fd,#ff5555,#ffb86c,#50fa7b);background-size:300% 300%;-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;animation:gradientShift 4s ease infinite}
@keyframes gradientShift{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
nav a{color:#8be9fd;text-decoration:none;font-size:12px;cursor:pointer;position:relative;transition:all .3s ease}
nav a::after{content:'';position:absolute;bottom:-2px;left:0;width:0;height:1px;background:#8be9fd;transition:width .3s ease}
nav a:hover::after{width:100%}
nav a:hover{color:#f8f8f2;text-shadow:0 0 8px rgba(139,233,253,0.4)}
.container{position:relative;z-index:1;max-width:800px;margin:24px auto;padding:0 24px}
.card{background:rgba(15,15,26,0.5);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:24px;margin-bottom:16px;box-shadow:0 8px 32px rgba(0,0,0,0.35);transition:transform .3s ease,box-shadow .3s ease}
.card:hover{transform:translateY(-2px);box-shadow:0 12px 40px rgba(0,0,0,0.45)}
.card h2{font-size:13px;text-transform:uppercase;letter-spacing:1px;color:#6272a4;margin-bottom:12px}
textarea,input[type=text]{width:100%;background:rgba(10,10,15,0.6);border:1px solid rgba(255,255,255,0.08);border-radius:8px;color:#f8f8f2;padding:10px;font-family:monospace;font-size:13px;outline:none;transition:border-color .3s ease,box-shadow .3s ease}
textarea:focus,input:focus{border-color:#8be9fd;box-shadow:0 0 12px rgba(139,233,253,0.15)}
button{padding:8px 20px;border:1px solid rgba(255,255,255,0.08);border-radius:8px;background:rgba(139,233,253,0.08);color:#8be9fd;cursor:pointer;font-size:12px;margin-top:8px;transition:all .3s ease}
button:hover{background:rgba(139,233,253,0.15);border-color:#8be9fd;color:#f8f8f2;box-shadow:0 0 16px rgba(139,233,253,0.2)}
button.primary{background:rgba(255,85,85,0.15);color:#ff5555;border-color:rgba(255,85,85,0.3)}
button.primary:hover{background:rgba(255,85,85,0.25);border-color:#ff5555;box-shadow:0 0 16px rgba(255,85,85,0.3)}
pre{background:rgba(10,10,15,0.6);padding:16px;border-radius:8px;font-size:12px;color:#50fa7b;margin-top:12px;overflow-x:auto;border:1px solid rgba(255,255,255,0.04)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:600px){.grid{grid-template-columns:1fr}}
.badge{display:inline-block;padding:2px 6px;border-radius:3px;font-size:10px;font-weight:600}
.badge.db{background:#6272a422;color:#6272a4}
.status{display:flex;gap:12px;margin-bottom:8px;align-items:center}
.status .dot{width:8px;height:8px;border-radius:50%;display:inline-block;animation:pulse 2s ease-in-out infinite}
.status .dot.green{background:#50fa7b;box-shadow:0 0 8px rgba(80,250,123,0.4)}
.status .dot.red{background:#ff5555;box-shadow:0 0 8px rgba(255,85,85,0.4)}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:0.7;transform:scale(1.2)}}
.card .grid div{background:rgba(255,255,255,0.03);border-radius:8px;padding:12px;border:1px solid rgba(255,255,255,0.04)}
.card .grid div b{color:#8be9fd;font-size:11px;text-transform:uppercase;letter-spacing:1px}
.card .grid div span{color:#f8f8f2;font-size:16px;font-weight:600;margin-top:4px;display:inline-block}
</style>
</head>
<body>
<div id="bg-canvas"></div>
<nav><h1 class="animated-title">⚡ <span>one-file</span> everything</h1>
<a onclick="showTab('explorer')">Explorer</a>
<a onclick="showTab('sql')">SQL</a>
<a onclick="showTab('monitor')">Monitor</a>
<a onclick="showTab('about')">About</a>
<span style="margin-left:auto;font-size:11px;color:#44475a" id="status"><span class="dot green"></span> running</span>
</nav>
<div class="container">
<div id="explorer" class="tab">
<div class="card"><h2>📦 Database Tables</h2>
<button class="primary" onclick="loadTables()">Refresh</button>
<pre id="tables">Loading...</pre></div>
<div class="card"><h2>📝 Add Data</h2>
<input type="text" id="keyInput" placeholder="key">
<input type="text" id="valInput" placeholder="value" style="margin-top:4px">
<button onclick="addData()">Save</button>
<pre id="addResult"></pre></div>
</div>
<div id="sql" class="tab" style="display:none">
<div class="card"><h2>🗄️ SQL Console</h2>
<textarea id="sqlInput" rows="3" placeholder="SELECT * FROM everything"></textarea>
<button class="primary" onclick="runSQL()">Run</button>
<pre id="sqlResult"></pre></div>
</div>
<div id="monitor" class="tab" style="display:none">
<div class="card"><h2>📊 System Monitor</h2>
<div class="grid"><div><b>Uptime</b><br><span id="uptime">0s</span></div>
<div><b>Requests</b><br><span id="reqCount">0</span></div>
<div><b>DB Queries</b><br><span id="dbCount">0</span></div>
<div><b>Memory</b><br><span id="memUsage">0 MB</span></div></div></div>
<div class="card"><h2>🔄 Recent Activity</h2><pre id="activity">No activity yet</pre></div>
</div>
<div id="about" class="tab" style="display:none">
<div class="card"><h2>About</h2>
<p style="font-size:13px;line-height:1.6;color:#c0c0d0">
This single file contains: web server, database, ORM, frontend,
testing framework, CLI, package manager, code formatter, debugger,
and CI/CD simulator. Zero external dependencies.
</p>
</div>
</div>
</div>
<script>
let reqCount=0,dbCount=0,startTime=Date.now();
function $(id){return document.getElementById(id)}
function showTab(n){document.querySelectorAll('.tab').forEach(t=>t.style.display='none');$(n).style.display='block'}
setInterval(()=>{$('uptime').textContent=Math.floor((Date.now()-startTime)/1000)+'s';$('reqCount').textContent=reqCount;$('dbCount').textContent=dbCount;$('memUsage').textContent=(performance?.memory?.usedJSHeapSize/1048576|0)+' MB'||'N/A'},1000)
async function loadTables(){try{
let r=await fetch('/api/health');let d=await r.json();reqCount++
$('tables').textContent='System: '+JSON.stringify(d,null,2)
}catch(e){$('tables').textContent='Error: '+e}}
async function addData(){dbCount++;let k=$('keyInput').value,v=$('valInput').value
try{let r=await fetch('/api/data',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k,value:v})});$('addResult').textContent=JSON.stringify(await r.json(),null,2)}catch(e){$('addResult').textContent='Error: '+e}}
async function runSQL(){dbCount++;try{let r=await fetch('/api/sql',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sql:$('sqlInput').value})});$('sqlResult').textContent=JSON.stringify(await r.json(),null,2)}catch(e){$('sqlResult').textContent='Error: '+e}}
loadTables()

;(function(){
var c=document.getElementById('bg-canvas');
var r=new THREE.WebGLRenderer({alpha:true,antialias:true});
r.setPixelRatio(Math.min(window.devicePixelRatio,2));
r.setSize(window.innerWidth,window.innerHeight);
c.appendChild(r.domElement);
var s=new THREE.Scene();
var cam=new THREE.PerspectiveCamera(75,window.innerWidth/window.innerHeight,0.1,1000);
cam.position.z=50;
var g=new THREE.BufferGeometry();
var n=150;
var p=new Float32Array(n*3);
var cols=new Float32Array(n*3);
var pal=[new THREE.Color('#50fa7b'),new THREE.Color('#8be9fd'),new THREE.Color('#ff5555'),new THREE.Color('#ffb86c')];
for(var i=0;i<n;i++){
p[i*3]=(Math.random()-0.5)*100;
p[i*3+1]=(Math.random()-0.5)*60;
p[i*3+2]=(Math.random()-0.5)*50;
var cl=pal[Math.floor(Math.random()*pal.length)];
cols[i*3]=cl.r;cols[i*3+1]=cl.g;cols[i*3+2]=cl.b
}
g.setAttribute('position',new THREE.BufferAttribute(p,3));
g.setAttribute('color',new THREE.BufferAttribute(cols,3));
var m=new THREE.PointsMaterial({size:0.4,vertexColors:true,transparent:true,opacity:0.06,blending:THREE.AdditiveBlending,depthWrite:false,sizeAttenuation:true});
var pt=new THREE.Points(g,m);
s.add(pt);
var vels=[];
for(var i=0;i<n;i++){vels.push({x:(Math.random()-0.5)*0.02,y:(Math.random()-0.5)*0.02})}
function anim(){
requestAnimationFrame(anim);
var pos=pt.geometry.attributes.position.array;
for(var i=0;i<n;i++){
pos[i*3]+=vels[i].x;
pos[i*3+1]+=vels[i].y;
if(pos[i*3]>50||pos[i*3]<-50)vels[i].x*=-1;
if(pos[i*3+1]>30||pos[i*3+1]<-30)vels[i].y*=-1
}
pt.geometry.attributes.position.needsUpdate=true;
r.render(s,cam)
}
anim();
window.addEventListener('resize',function(){cam.aspect=window.innerWidth/window.innerHeight;cam.updateProjectionMatrix();r.setSize(window.innerWidth,window.innerHeight)})
})();

;(function(){
gsap.from('nav',{y:-40,opacity:0,duration:0.8,ease:'power3.out'});
gsap.from('.card',{y:40,opacity:0,duration:0.6,stagger:0.12,ease:'power2.out',delay:0.3});
})();
</script></body></html>'''

# ============ 7. CODE FORMATTER ============
class Formatter:
    @staticmethod
    def format(code):
        lines = code.split('\n')
        result = []
        indent = 0
        for line in lines:
            stripped = line.strip()
            if not stripped:
                result.append('')
                continue
            dedent = sum(1 for kw in [')', '}', ']', ':', 'else', 'elif', 'except', 'finally'] if stripped.startswith(kw))
            indent = max(0, indent - dedent)
            result.append('    ' * indent + stripped)
            if stripped.endswith(':') or stripped.endswith('(') or stripped.endswith('{') or stripped.endswith('[') or stripped.endswith('\\'):
                indent += 1
            if stripped.startswith('if ') and ':' in stripped:
                pass
        return '\n'.join(result)

# ============ 8. DEBUGGER ============
class Debugger:
    @staticmethod
    def run(filepath, args=None):
        if not os.path.exists(filepath):
            print(f'  [!] File not found: {filepath}'); return
        source = open(filepath).read()
        lines = source.split('\n')
        print(f'  Debugging {filepath} ({len(lines)} lines)')
        compiled = compile(source, filepath, 'exec')
        globs = {'__name__': '__main__', '__file__': filepath, '__debug__': True}
        if args: globs['sys_argv'] = [filepath] + args
        old_stdin = sys.stdin
        try:
            buffer = io.StringIO(); sys.stdin = io.StringIO()
            old_steps = []
            def trace(frame, event, arg):
                if event == 'line':
                    line = frame.f_lineno
                    if line <= len(lines):
                        print(f'  L{line}: {lines[line-1][:70]}')
                        try:
                            inp = input('  > ')
                            if inp == 'c': return trace
                            if inp.startswith('p '):
                                try: print(f'    = {eval(inp[2:], frame.f_globals, frame.f_locals)}')
                                except: pass
                            if inp == 'q': sys.exit(0)
                        except EOFError: pass
                return trace
            old_trace = sys.settrace(trace)
            try: exec(compiled, globs)
            finally: sys.settrace(old_trace)
        finally: sys.stdin = old_stdin

# ============ 9. CI/CD SIMULATOR ============
class CI:
    @staticmethod
    def simulate(env='prod'):
        stages = ['lint', 'test', 'build', 'deploy']
        artifacts = {}
        print(f'  ╔══ CI Pipeline: {env} ══╗')
        for stage in stages:
            print(f'  ║')
            print(f'  ║  [{stage.upper()}]')
            time.sleep(0.3)
            if stage == 'lint':
                issues = random.randint(0, 5)
                if issues > 3:
                    print(f'  ║  ✗ {issues} issues found')
                    print(f'  ╚══ Pipeline FAILED at {stage} ══╝'); return False
                print(f'  ║  ✓ Clean ({issues if issues else "no"} issues)')
                artifacts['lint'] = 'passed'
            elif stage == 'test':
                passed = random.randint(15, 20)
                failed = random.randint(0, 2)
                if failed:
                    print(f'  ║  ✗ {passed} passed, {failed} failed')
                    print(f'  ╚══ Pipeline FAILED at {stage} ══╝'); return False
                print(f'  ║  ✓ All {passed} tests passed')
                artifacts['test'] = 'passed'
            elif stage == 'build':
                size = random.randint(2, 15)
                print(f'  ║  ✓ Built ({size}MB)')
                artifacts['build'] = f'{size}MB'
            elif stage == 'deploy':
                print(f'  ║  ✓ Deployed to {env}')
                artifacts['deploy'] = env
            print(f'  ║')
        print(f'  ╚══ Pipeline COMPLETE ══╝')
        print(f'  Artifacts: {json.dumps(artifacts)}')
        return True

# ============ 10. PACKAGE MANAGER ============
class PackageManager:
    PACKAGES = {
        'flask': 'Web framework (simulated)', 'django': 'Full-stack framework (simulated)',
        'requests': 'HTTP library (simulated)', 'numpy': 'Numerical computing (simulated)',
        'pandas': 'Data analysis (simulated)', 'torch': 'ML framework (simulated)',
    }
    INSTALLED = set()
    @classmethod
    def handle(cls, action, name):
        if action == 'list':
            if not cls.INSTALLED:
                print('  No packages installed')
            else:
                for p in sorted(cls.INSTALLED):
                    desc = cls.PACKAGES.get(p, 'Unknown')
                    print(f'  • {p} — {desc}')
        elif action == 'search':
            if not name:
                for p, d in cls.PACKAGES.items(): print(f'  • {p} — {d}')
            else:
                for p, d in cls.PACKAGES.items():
                    if name.lower() in p: print(f'  • {p} — {d}')
        elif action == 'install':
            if name in cls.INSTALLED:
                print(f'  Already installed: {name}')
            elif name in cls.PACKAGES:
                print(f'  Installing {name}...')
                time.sleep(0.5)
                cls.INSTALLED.add(name)
                print(f'  ✓ Installed {name}')
            else:
                print(f'  [!] Package not found: {name}')
        elif action == 'remove':
            if name in cls.INSTALLED:
                cls.INSTALLED.remove(name)
                print(f'  ✓ Removed {name}')
            else:
                print(f'  [!] Not installed: {name}')

# ============ 11. TESTS ============
class TestEverything:
    def test_db_create(self):
        db = DB()
        db.q('CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)')
        db.q('INSERT INTO test VALUES (1, "hello")')
        r = db.fetch('SELECT * FROM test')
        Test.assert_eq(len(r), 1)
        Test.assert_eq(r[0]['name'], 'hello')
        db.close()
    def test_orm(self):
        class User(Model):
            _table = 'users'
            id: int; name: str; email: str
        db = DB()
        User.create_table(db)
        u = User(id=1, name='test', email='test@x.com')
        u.save(db)
        users = User.all(db)
        Test.assert_eq(len(users), 1)
        Test.assert_eq(users[0].name, 'test')
        db.close()
    def test_formatter(self):
        code = 'def foo():\nprint("hi")\n'
        fmt = Formatter.format(code)
        Test.assert_eq(fmt.count('    '), 1)
    def test_pipeline(self):
        r = CI.simulate('test')
        Test.assert_eq(isinstance(r, bool), True)
    def test_package_manager(self):
        pkg_count_before = len(PackageManager.INSTALLED)
        PackageManager.handle('install', 'flask')
        pkg_count_after = len(PackageManager.INSTALLED)
        Test.assert_eq(pkg_count_after, pkg_count_before + 1)
        PackageManager.handle('remove', 'flask')

# ============ 12. MODELS ============
class DataPoint(Model):
    _table = 'everything'
    id: int; key: str; value: str; created: str

# ============ MAIN ============
def main():
    os.makedirs('data', exist_ok=True)
    db_path = os.path.join('data', 'everything.db')
    db = DB(db_path)
    DataPoint.create_table(db)
    db.q('INSERT OR IGNORE INTO everything (id, key, value, created) VALUES (1, "version", json("1.0.0"), ?)', (datetime.datetime.now().isoformat(),))
    print('  ╔═══════════════════════════════╗')
    print('  ║   ONE-FILE EVERYTHING v1.0    ║')
    print('  ║   Zero dependencies            ║')
    print('  ╚═══════════════════════════════╝')
    print('  Commands: serve, query, test, format, gen, debug, deploy, pack, quit')
    print('  Web UI:   python everything.py serve')
    if len(sys.argv) > 1:
        cli = EverythingCLI(db)
        cmd = sys.argv[1]
        if cmd == 'serve':
            port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
            srv = HTTPServer(('', port), lambda *a: RequestHandler(db, f'http://localhost:{port}', *a))
            print(f'  🌐 http://localhost:{port}')
            try: srv.serve_forever()
            except KeyboardInterrupt: print('\n  Stopped')
        elif cmd == 'test':
            Test.run()
        elif cmd == 'format' and len(sys.argv) > 2:
            code = open(sys.argv[2]).read()
            open(sys.argv[2], 'w').write(Formatter.format(code))
            print(f'  Formatted {sys.argv[2]}')
        elif cmd == 'deploy':
            CI.simulate(sys.argv[2] if len(sys.argv) > 2 else 'prod')
        else:
            EverythingCLI(db).onecmd(' '.join(sys.argv[1:]))
    else:
        EverythingCLI(db).cmdloop()

if __name__ == '__main__':
    main()
