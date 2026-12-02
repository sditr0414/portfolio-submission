#!/usr/bin/env python3
"""Export the actual web artboards, not a second print design.

python tools/scripts/export_pdf.py [--browser /path/to/chromium]
The browser must have a Korean font installed. No font files are distributed.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys
import fitz
from playwright.sync_api import sync_playwright
from make_preview import build_preview

ROOT=Path(__file__).resolve().parents[2]
PDF_DIR=ROOT/'docs'/'assets'/'pdf'
WIDTH,HEIGHT=1120,630

def finalize(path:Path,items:list[dict],handout:bool=False)->None:
    doc=fitz.open(path)
    lookup={item['id']:n for n,item in enumerate(items)}
    for pg in doc:
        if not handout:
            # Chromium can round physical paper size up by <1px. Trim the page box itself to the
            # artboard so viewers never show the blank strip (mediabox is in PDF bottom-up units).
            top=pg.mediabox.y1
            pg.set_mediabox(fitz.Rect(0,top-HEIGHT*.75,WIDTH*.75,top))
        # Submission PDFs carry no clickable links (buttons and tabs are hidden in export/print CSS).
        for lnk in pg.get_links():
            pg.delete_link(lnk)
    toc=[];previous=None
    for n,item in enumerate(items):
        level=2 if previous==item['project'] else 1
        previous=item['project']
        toc.append([level,item['title'],n//2+1 if handout else n+1])
    doc.set_toc(toc)
    doc.set_metadata({'title':'정승호 포트폴리오 · '+('A4 2슬라이드' if handout else '16:9 슬라이드'),
        'author':'정승호','creator':'Portfolio web artboards / Chromium','subject':'화면과 동일한 페이지 디자인'})
    tmp=path.with_suffix('.tmp.pdf');doc.save(tmp,garbage=4,deflate=True);doc.close();tmp.replace(path)


def pdf_font_css(text:str)->str:
    """Chromium writes CFF (OpenType) fonts such as Noto Sans CJK as Type3 glyphs, which can corrupt
    glyphs on some pages. Convert the used glyphs of the installed Noto Sans CJK KR faces to TrueType
    outlines (same design and metrics) so the PDF embeds real fonts. Nothing is written to the repo."""
    if not Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').exists():return windows_font_css(text)
    import base64,io
    from fontTools.ttLib import TTCollection,newTable
    from fontTools import subset
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    chars=set(text)|set(' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,:;!?()[]{}<>/-–—_+=*&%#@\'"·×→←↗°²')
    css=[]
    for weight,face in [(400,'Regular'),(500,'Medium'),(700,'Bold'),(900,'Black')]:
        coll=TTCollection(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{face}.ttc')
        font=next(f for f in coll.fonts if f['name'].getDebugName(1).startswith('Noto Sans CJK KR'))
        opts=subset.Options();opts.layout_features=['*'];opts.name_IDs=['*'];opts.notdef_outline=True
        sub=subset.Subsetter(opts);sub.populate(text=''.join(sorted(chars)));sub.subset(font)
        gs=font.getGlyphSet();order=font.getGlyphOrder();glyphs={}
        for g in order:
            pen=TTGlyphPen(gs);gs[g].draw(Cu2QuPen(pen,1.0,reverse_direction=True));glyphs[g]=pen.glyph()
        font['loca']=newTable('loca');glyf=font['glyf']=newTable('glyf');glyf.glyphOrder=order;glyf.glyphs=glyphs
        del font['CFF ']
        if 'VORG' in font:del font['VORG']
        maxp=font['maxp']=newTable('maxp');maxp.tableVersion=0x00010000
        for k in ('maxZones',):setattr(maxp,k,1)
        for k in ('maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements'):setattr(maxp,k,0)
        font['head'].glyphDataFormat=0;font.sfntVersion='\x00\x01\x00\x00';font['post'].formatType=3.0
        buf=io.BytesIO();font.save(buf)
        css.append('@font-face{font-family:"PdfNotoKR";font-weight:%d;src:url(data:font/ttf;base64,%s) format("truetype")}'%(weight,base64.b64encode(buf.getvalue()).decode()))
    css.append(':root{--font:"PdfNotoKR","Noto Sans CJK KR",sans-serif!important}')
    return ''.join(css)

def windows_font_css(text:str)->str:
    """Windows: the installed Noto Sans KR is a variable TrueType font, which Chromium writes as Type3.
    Cut static 400/500/700/900 instances of the used glyphs so the PDF embeds real fonts, as on Linux."""
    import base64,io,os
    from fontTools.ttLib import TTFont
    from fontTools import subset
    from fontTools.varLib import instancer
    src=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'NotoSansKR-VF.ttf'
    if not src.exists():return ''
    chars=set(text)|set(map(chr,range(32,127)))|set('·×→←↗°²–—')
    css=[]
    for weight in (400,500,700,900):
        font=instancer.instantiateVariableFont(TTFont(src),{'wght':weight})
        opts=subset.Options();opts.layout_features=['*'];opts.name_IDs=['*'];opts.notdef_outline=True
        sub=subset.Subsetter(opts);sub.populate(text=''.join(sorted(chars)));sub.subset(font)
        buf=io.BytesIO();font.save(buf)
        css.append('@font-face{font-family:"PdfNotoKR";font-weight:%d;src:url(data:font/ttf;base64,%s) format("truetype")}'%(weight,base64.b64encode(buf.getvalue()).decode()))
    css.append(':root{--font:"PdfNotoKR","Noto Sans KR",sans-serif!important}')
    return ''.join(css)

def geometry_script(selector):
    return '''() => [...document.querySelectorAll(SELECTOR)].map(s=>{
      const r=s.getBoundingClientRect(),f=s.querySelector('.slide-footer').getBoundingClientRect();
      return {id:s.id,width:r.width,height:r.height,
        footerTop:f.top-r.top,
        bodyBottom:Math.max(...[...s.querySelector('.slide-body').children].map(c=>c.getBoundingClientRect().bottom))-r.top,
        text:s.innerText,
        styles:[...s.querySelectorAll('h1,h2,h3,p,img')].filter(e=>e.getClientRects().length).map(e=>{let c=getComputedStyle(e),b=e.getBoundingClientRect();return{tag:e.tagName,font:c.fontSize,family:c.fontFamily,line:c.lineHeight,width:b.width,height:b.height,x:b.left-r.left,y:b.top-r.top};})
      };
    })'''.replace('SELECTOR',json.dumps(selector))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--browser');ap.add_argument('--review',type=Path)
    args=ap.parse_args()
    review=args.review or ROOT/'work'/'qa';review.mkdir(parents=True,exist_ok=True)
    PDF_DIR.mkdir(parents=True,exist_ok=True)
    html=build_preview(include_pdfs=False)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser or shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,reduced_motion='reduce')
        page.set_content(html,wait_until='load');page.evaluate('document.fonts.ready')
        app_js=(ROOT/'docs'/'assets'/'js'/'app.js').read_text(encoding='utf-8')
        font_css=pdf_font_css(page.evaluate('document.documentElement.textContent')+app_js)
        if font_css:page.add_style_tag(content=font_css)
        page.evaluate('document.fonts.ready')
        page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
        items=page.evaluate("()=>Portfolio.slides.map(s=>({id:s.id,project:s.dataset.project,title:s.querySelector('h2')?.textContent||'정승호 소개'}))")
        # Compare canonical artboards independently of the presentation viewport scale.
        page.add_style_tag(content='.deck-ready{--deck-scale:1!important;--deck-last-scale:1!important}')
        before=page.evaluate(geometry_script('main .slide'))
        if args.review:
            page.screenshot(path=str(review/'web-desktop.png'))
            for item in items:
                loc=page.locator('#'+item['id']);loc.scroll_into_view_if_needed();page.wait_for_timeout(120)
                loc.screenshot(path=str(review/f"web-{item['id']}.png"))
        # Screen CSS is preserved, including type, image placement, borders, and colors.
        page.evaluate('Portfolio.setExportMode(true)');page.emulate_media(media='screen')
        exported=page.evaluate(geometry_script('main .slide'))
        for a,b in zip(before,exported):
            assert a['styles']==b['styles'],f"Screen/export geometry differs: {a['id']}"
            assert b['bodyBottom']<=b['footerTop']-5,f"Text overlaps footer: {b['id']}"
            assert b['height']==HEIGHT and b['width']==WIDTH
        if args.review:
            for item in items:
                loc=page.locator('#'+item['id']);loc.scroll_into_view_if_needed();page.wait_for_timeout(100)
                loc.screenshot(path=str(review/f"canonical-{item['id']}.png"))
        page.pdf(path=str(PDF_DIR/'slides.pdf'),width=f'{WIDTH}px',height=f'{HEIGHT}px',print_background=True,prefer_css_page_size=True,display_header_footer=False,tagged=True)
        # Browser two-up uses exactly the same cloned slide, with proportional outer zoom only.
        page.evaluate('Portfolio.setExportMode(false);Portfolio.setOutputMode("handout")')
        page.emulate_media(media='print');page.evaluate('document.fonts.ready')
        page.pdf(path=str(PDF_DIR/'handout.pdf'),prefer_css_page_size=True,print_background=True,display_header_footer=False,tagged=True)
        browser.close()
    for filename,handout in [('slides.pdf',False),('handout.pdf',True)]:finalize(PDF_DIR/filename,items,handout)
    with fitz.open(PDF_DIR/'slides.pdf') as one,fitz.open(PDF_DIR/'handout.pdf') as two:
        assert len(one)==len(items),(len(one),len(items))
        assert len(two)==(len(one)+1)//2
        chars=lambda t:Counter(re.sub(r'\s+','',t))
        for n,pg in enumerate(two):
            expected=''.join(one[i].get_text() for i in range(2*n,min(2*n+2,len(one))))
            assert not chars(expected)-chars(pg.get_text()),f'Missing text on handout page {n+1}'
        sizes={'slide_pages':len(one),'handout_pages':len(two),'slide_size_pt':list(one[0].rect),'handout_size_pt':list(two[0].rect)}
    (review/'export-check.json').write_text(json.dumps({'sizes':sizes,'screen_export_geometry_identical':True,'slides':[{k:v for k,v in i.items() if k not in ('styles','text')} for i in exported]},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(sizes,ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except Exception as exc:print(f'Export failed: {exc}',file=sys.stderr);raise
