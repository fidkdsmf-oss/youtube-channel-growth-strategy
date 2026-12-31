"""A real, working focus timer. Screenshots come from running it in Chromium."""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))

HEAD = """<!doctype html><meta name=viewport content="width=device-width">
<body><style>body{margin:0;background:#fff;color:#000;font-family:serif}</style>
"""
PARTS = [
    """<main>
  <p class=tag>TODAY</p>
  <h1>One thing<br>at a time.</h1>
</main>
""",
    """<style>
 body{background:#100e0c;color:#f4efe6;font-family:'Inter Display',Inter}
 main{padding:34px 30px}
 .tag{color:#e97848;letter-spacing:5px;font-size:13px;font-weight:700}
 h1{font-size:54px;line-height:1.02;margin:6px 0 26px;letter-spacing:-2px}
</style>
""",
    """<div id=ring><b id=time>25:00</b></div>
<style>
 #ring{width:270px;height:270px;margin:0 auto;border-radius:50%;
   display:grid;place-items:center;
   background:radial-gradient(#100e0c 61%,transparent 62%),
     conic-gradient(#e97848 var(--p,8%),#2a2521 0)}
 #time{font-size:66px;letter-spacing:-2px}
</style>
""",
    """<button id=go>Start focusing</button>
<style>
 button{display:block;width:100%;margin-top:30px;padding:20px;border:0;
   border-radius:18px;background:#e97848;color:#160b05;
   font:700 20px 'Inter Display',Inter}
</style>
""",
    """<script>
let s = 1500, id;
go.onclick = () => {
  go.textContent = 'Focusing\u2026';
  id = id || setInterval(() => {
    s--;
    time.textContent =
      `${s/60|0}:${String(s%60).padStart(2,'0')}`;
    ring.style.setProperty('--p', 8+(1500-s)*9+'%');
  }, 1000);
};
</script>
""",
]
W_CSS, H_CSS = 390, 640


def build(out):
    os.makedirs(out, exist_ok=True)
    pages = [HEAD + ''.join(PARTS[:n]) for n in range(1, len(PARTS) + 1)]
    subprocess.run(['node', os.path.join(HERE, 'shoot.js'), out], check=True, text=True,
                   input=json.dumps(dict(pages=pages, width=W_CSS, height=H_CSS)))
