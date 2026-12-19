#!/usr/bin/env python3
"""Render the saved Anthropic page of Dec. 18, 2026 (anthropic_page/expanding-safeguards-ai-research.html, its
address and read time in anthropic_page/INDEX.tsv) and cut the passage that holds the sentence on laws.
The page's own scripts are removed from a working copy (nothing of the page runs); its stylesheets and fonts are
read from the page's own site, and each one read is saved under anthropic_page/resources/ with its sha256, so the
render can be made again from the saved bytes (--offline). The sentence is found in the rendered text, marked with
a translucent highlight, and the passage is cut with the paragraph before it. Writes anthropic_page/crop.png,
anthropic_page/crop.json. Needs Playwright with Chromium."""
import hashlib, json, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent
PAGE = HERE / 'anthropic_page' / 'expanding-safeguards-ai-research.html'
RES = HERE / 'anthropic_page' / 'resources'
SITE = 'https://www.anthropic.com'
MARK = ('we support laws that would apply to every frontier developer, including us, with waiting periods of perhaps '
        '60–90 days and government power to block training runs or model releases.')
LEAD = 'These steps are voluntary. We would prefer them not to be: '


def main():
    offline = '--offline' in sys.argv
    vw = int(sys.argv[sys.argv.index('--viewport') + 1]) if '--viewport' in sys.argv else 1200
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'crop'
    with_prev = '--with-prev' in sys.argv
    raw = PAGE.read_text(encoding='utf-8')
    work = re.sub(r'(?is)<script\b[^>]*>.*?</script>', '', raw)
    work = re.sub(r'(?is)<script\b[^>]*/>', '', work)
    RES.mkdir(parents=True, exist_ok=True)
    idx = RES / 'INDEX.tsv'
    saved = {}
    if idx.exists():
        for line in idx.read_text(encoding='utf-8').splitlines()[1:]:
            u, fn, sha = line.split('\t')[:3]
            saved[u] = fn
    log = []
    DOC = SITE + '/news/expanding-safeguards-ai-research'
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': vw, 'height': 900}, device_scale_factor=2)
        pg = ctx.new_page()

        def route(r):
            u = r.request.url
            if u == DOC:
                return r.fulfill(status=200, body=work, headers={'content-type': 'text/html; charset=utf-8'})
            if re.search(r'\.(css|woff2?)(\?|$)', u):
                if u in saved:
                    body = (RES / saved[u]).read_bytes()
                    ct = 'text/css' if '.css' in u else 'font/woff2'
                    return r.fulfill(status=200, body=body, headers={'content-type': ct, 'access-control-allow-origin': '*'})
                if offline:
                    return r.abort()
                resp = r.fetch()
                body = resp.body()
                fn = hashlib.sha256(u.encode()).hexdigest()[:16] + ('.css' if '.css' in u else '.woff2')
                (RES / fn).write_bytes(body)
                log.append((u, fn, hashlib.sha256(body).hexdigest(), str(resp.status)))
                saved[u] = fn
                return r.fulfill(status=resp.status, body=body, headers={'content-type': resp.headers.get('content-type', 'text/css'), 'access-control-allow-origin': '*'})
            return r.abort()
        pg.route('**/*', route)
        pg.goto(DOC, wait_until='load')
        pg.wait_for_timeout(800)
        found = pg.evaluate("""([lead, mark, withPrev]) => {
            const ps = [...document.querySelectorAll('p')];
            const p = ps.find(e => e.textContent.replace(/\\s+/g,' ').includes(lead.trim()));
            if (!p) return {ok:false, why:'no paragraph'};
            const text = p.textContent.replace(/\\s+/g,' ').trim();
            // wrap the marked words: walk text nodes and wrap the range
            const full = p.textContent; const i = full.indexOf('we support'); const j = full.indexOf('releases.') + 'releases.'.length;
            if (i < 0 || j < i) return {ok:false, why:'no range', text};
            const range = document.createRange(); let pos = 0, sN=null, sO=0, eN=null, eO=0;
            const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
            while (w.nextNode()) { const n = w.currentNode, L = n.textContent.length;
              if (sN === null && pos + L > i) { sN = n; sO = i - pos; }
              if (eN === null && pos + L >= j) { eN = n; eO = j - pos; }
              pos += L; }
            range.setStart(sN, sO); range.setEnd(eN, eO);
            const rects = [...range.getClientRects()].map(r => ({x:r.left+scrollX, y:r.top+scrollY, w:r.width, h:r.height}));
            const marked = range.toString().replace(/\\s+/g,' ');
            for (const r of rects) { const d = document.createElement('div');
              d.style.cssText = `position:absolute;left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;background:rgba(201,100,66,0.20);pointer-events:none;z-index:9999`;
              const u = document.createElement('div'); u.style.cssText = `position:absolute;left:${r.x}px;top:${r.y + r.h + 1}px;width:${r.w}px;height:3px;background:#c96442;pointer-events:none;z-index:9999`; document.body.appendChild(u);
              document.body.appendChild(d); }
            const prev = p.previousElementSibling; const pb = p.getBoundingClientRect();
            const top = (withPrev && prev) ? prev.getBoundingClientRect().top : pb.top;
            return {ok:true, text, marked, box:{x:pb.left+scrollX-16, y:top+scrollY-14, w:pb.width+32, h:(pb.bottom-top)+30}};
        }""", [LEAD, MARK, with_prev])
        if not found.get('ok'):
            raise SystemExit('the passage was not found: ' + json.dumps(found))
        if found['marked'] != MARK:
            raise SystemExit('the marked words differ from the sentence: ' + found['marked'])
        bx = found['box']
        pg.screenshot(path=str(HERE / 'anthropic_page' / (out + '.png')), clip={'x': bx['x'], 'y': bx['y'], 'width': bx['w'], 'height': bx['h']}, full_page=True)
        b.close()
    if log:
        new = not idx.exists()
        with open(idx, 'a', encoding='utf-8') as f:
            if new:
                f.write('address\tfile\tsha256\thttp_status\n')
            for row in log:
                f.write('\t'.join(row) + '\n')
    page_sha = hashlib.sha256(PAGE.read_bytes()).hexdigest()
    json.dump({'page': PAGE.name, 'page_sha256': page_sha, 'paragraph_text': found['text'], 'marked': found['marked'],
               'clip_css_px': found['box'], 'scale': 2, 'viewport_css_px': vw, 'resources_read_live': len(log)},
              open(HERE / 'anthropic_page' / (out + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('crop written; paragraph:', found['text'])


if __name__ == '__main__':
    main()
