"""Prints the pieces: lays each one out as a web page and photographs its ink, without the paper. python3 press.py [ids]
Ink pictures go to <work>/ink/<id>.png (transparent where nothing is printed)."""
import os, sys, cv2, subprocess, html, concurrent.futures as cf
WORK = os.environ.get('PRINT_WORK', os.path.expanduser('~/work')) + '/'
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
FONTS = {'over': 'Overpass', 'type': 'SpecialElite-Regular', 'mono': 'CutiveMono-Regular', 'fell': 'IMFeENrm28P', 'felli': 'IMFeENit28P', 'fellb': 'IMFePIrm28P', 'black': 'UnifrakturCook-Bold',
         'caveat': 'Caveat', 'reenie': 'ReenieBeanie', 'apple': 'HomemadeApple-Regular', 'nothing': 'NothingYouCouldDo', 'belle': 'LaBelleAurore', 'gloria': 'GloriaHallelujah', 'marker': 'PermanentMarker-Regular',
         'rock': 'RockSalt-Regular', 'dawn': 'DawningofaNewDay', 'down': 'JustMeAgainDownHere', 'cover': 'CoveredByYourGrace', 'cedar': 'Cedarville-Cursive', 'zeyada': 'Zeyada', 'child': 'Gaegu-Regular', 'school': 'Schoolbell-Regular',
         'shadow': 'ShadowsIntoLight', 'oswald': 'Oswald', 'anton': 'Anton-Regular', 'bebas': 'BebasNeue-Regular', 'slab': 'AlfaSlabOne-Regular', 'rye': 'Rye-Regular', 'lobster': 'Lobster-Regular', 'yellow': 'Yellowtail-Regular',
         'play': 'PlayfairDisplay', 'frank': 'LibreFranklin', 'share': 'ShareTechMono-Regular', 'lcd': 'VT323-Regular', 'domine': 'Domine', 'kreon': 'Kreon', 'stencil': 'StardosStencil-Bold', 'form': 'PetitFormalScript-Regular'}
CSS = ''.join("@font-face{font-family:%s;src:url('file://%sfonts/%s.ttf');font-weight:100 900}" % (k, WORK, v) for k, v in FONTS.items()) + "@font-face{font-family:cedar;src:url('file://%sfonts/Caveat.ttf');font-weight:100 900;unicode-range:U+44}" % WORK + '''

*{box-sizing:border-box;margin:0;padding:0}html,body{background:transparent;overflow:hidden}body{position:relative;width:100vw;height:100vh;color:#1a1714;font-family:frank;-webkit-font-smoothing:antialiased}
.abs{position:absolute}[data-w]{display:inline-block;white-space:nowrap}.c{text-align:center}.r{text-align:right}.fill{position:absolute;inset:0}.hw{-webkit-text-stroke:.026em}'''
# data-w: the width in millimetres that a line of text is made to fill
FIT = r"""<script>document.fonts.ready.then(()=>{let n=7;const r=()=>(n=(n*16807)%2147483647)/2147483647-.5;for(const e of document.querySelectorAll('.hw')){const T=document.createTreeWalker(e,4),L=[];while(T.nextNode())L.push(T.currentNode);for(const t of L){const f=document.createDocumentFragment();for(const w of t.data.split(/(\s+)/)){if(!w.trim()){f.append(w);continue}const s=document.createElement('span');s.textContent=w;s.style.cssText=`display:inline-block;transform:translate(${r()*.05}em,${r()*.11}em) rotate(${r()*2.6}deg) scale(${1+r()*.07});opacity:${.86+r()*.28}`;f.append(s)}t.replaceWith(f)}}for(const e of document.querySelectorAll('[data-w]')){const w=e.dataset.w*96/25.4,f=parseFloat(getComputedStyle(e).fontSize);e.style.fontSize=f*w/e.offsetWidth+'px'}})</script>"""
def ink(p):
    """One piece. Its page is measured in millimetres then enlarged to the size of the texture."""
    os.makedirs(WORK + 'ink', exist_ok=True); w, h = p['size']; W, H = round(w * 96 / 25.4), round(h * 96 / 25.4); tall = max(H, 500); k = p['px'] / max(W, H); s = max(k, .75); src = WORK + 'ink/%s.html' % p['id']; out = WORK + 'ink/%s.png' % p['id']
    open(src, 'w').write('<!doctype html><meta charset=utf8><style>%s:root{font-size:4px}body{width:%gmm!important;height:%gmm!important;overflow:hidden}%s</style><body>%s%s' % (CSS, w, h, p.get('css', ''), p['html'], FIT))
    prof = WORK + 'chrome/' + p['id']
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-background-networking', '--disable-component-update', '--no-first-run', '--hide-scrollbars', '--allow-file-access-from-files', '--user-data-dir=' + prof, '--default-background-color=00000000', '--window-size=%d,%d' % (max(W, 500), tall),
                    '--force-device-scale-factor=%.5f' % s, '--virtual-time-budget=3000', '--screenshot=' + out, 'file://' + src], capture_output=True, timeout=90)
    subprocess.run(['rm', '-rf', prof]); im = cv2.imread(out, cv2.IMREAD_UNCHANGED)[:round(H * s), :round(W * s)]; cv2.imwrite(out, im if s == k else cv2.resize(im, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA)); return out      # Chrome has no windows or scales smaller than these, so the rest is cut off and shrunk here
if __name__ == '__main__':
    from pieces import PIECES
    want = [p for p in PIECES if not sys.argv[1:] or p['id'] in sys.argv[1:]]
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(ink, want))
    print(len(want), 'printed')
