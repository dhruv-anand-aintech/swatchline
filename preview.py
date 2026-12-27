"""Bundle the same preview as a single offline HTML file."""
from pathlib import Path
from base64 import b64encode

root = Path('worker/public')
html = (root/'index.html').read_text()
# The offline Pantone file has no external Hex assets.
html = html.replace('href="?hex"', 'href="https://swatchline.ainorthstar.tech/?hex"')
for mode in ('Underline','Ink','Highlight'):
    name = mode+'.woff2'
    payload = b64encode((root/name).read_bytes()).decode()
    html = html.replace('url('+name+'?v=2)', 'url(data:font/woff2;base64,'+payload+')')
html = html.replace("await fetch('colors.json').then(r=>r.json())", (root/'colors.json').read_text())
archive = b64encode((root/'Swatchline.zip').read_bytes()).decode()
html = html.replace('href="Swatchline.zip?v=2" download', 'href="data:application/zip;base64,'+archive+'" download="Swatchline.zip"')
Path('Swatchline.html').write_text(html)
