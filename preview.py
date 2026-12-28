"""Bundle the same preview as a single offline HTML file."""
from pathlib import Path
from base64 import b64encode

root = Path('worker/public')
html = (root/'index.html').read_text()
# The offline Pantone file has no external Hex assets.
html = html.replace('href="?hex#demo"', 'href="https://swatchline.ainorthstar.tech/?hex#demo"')
html = html.replace('download>Download Word demo', 'download="Swatchline.docx">Download Word demo')
for name, mime in [('Swatchline.docx','application/vnd.openxmlformats-officedocument.wordprocessingml.document'),('launch.mp4','video/mp4'),('launch.jpg','image/jpeg'),('northstar.jpg','image/jpeg')]:
    html = html.replace(name+"?v=palette", name)
    data = b64encode((root/name).read_bytes()).decode()
    html = html.replace('"'+name+'"', '"data:'+mime+';base64,'+data+'"')
cards = ['data:image/webp;base64,'+b64encode((root/'chips'/f'{i}.webp').read_bytes()).decode() for i in range(8)]
html = html.replace("'chips/'+index+'.webp?v=palette'", repr(cards)+'[index]')
for mode in ('Underline','Ink','Highlight'):
    name = mode+'.woff2'
    payload = b64encode((root/name).read_bytes()).decode()
    html = html.replace('url('+name+'?v=31)', 'url(data:font/woff2;base64,'+payload+')')
archive = b64encode((root/'Swatchline.zip').read_bytes()).decode()
html = html.replace('href="Swatchline.zip?v=31" download', 'href="data:application/zip;base64,'+archive+'" download="Swatchline.zip"')
html = html.replace('href="Swatchline.zip?v=31"', 'href="data:application/zip;base64,'+archive+'"')
Path('Swatchline.html').write_text(html)
