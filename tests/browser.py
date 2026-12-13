from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    errors=[]
    for width in [390,320,360,430,768,820,1024,1280,1440,1920]:
        p=browser.new_page(viewport={'width':width,'height':844},
                           permissions=['clipboard-read','clipboard-write'])
        p.set_default_timeout(3500)
        p.on('pageerror',lambda e: errors.append(str(e)))
        def route(r):
            name=r.request.url.split('/')[-1]
            if name.startswith('single-'):
                r.fulfill(path=name[7:],content_type='text/html; charset=utf-8')
            elif name=='before':
                r.fulfill(body=subprocess.check_output(['git','show','cb6bca9:index.html']),content_type='text/html; charset=utf-8')
            elif name=='lookup':
                r.fulfill(path='dev/lookup.html',content_type='text/html; charset=utf-8')
            elif name.startswith('api?'):
                r.fulfill(json={'keys':['영도구'],'rows':[{'title':'긴제목'*70,'source':'test','published':'2026-10-23','link':'https://example.org','id':'1'}],'at':'2026-10-23','total':1})
            elif name in [f.name for f in Path('dist').iterdir()]:
                r.fulfill(path='dist/'+name)
            else:
                r.abort()
        p.route('**/*',route)
        base='https://local.test/'
        loc=p.locator
        def go(n):
            p.evaluate('n=>location.hash=n',n)
            p.wait_for_function('n=>state.route===n',arg=n)
            if loc('#results').count():
                expect(loc('#results')).to_have_attribute('aria-busy','false')
        def fit(label):
            extra=p.evaluate('document.documentElement.scrollWidth-innerWidth')
            if extra: errors.append((width,label,extra))
        def count(n):
            expect(loc('#resultCount')).to_have_text(str(n))
        if width in (390,1440):
            p.goto(base+'before#reports')
            count(7)
            p.screenshot(path=f'/tmp/before-{width}.png')
        p.goto(base+'index.html')
        for n in p.evaluate('Object.keys(names)'):
            go(n)
            fit(n)
        go('reports')
        count(7)
        if width in (390,1440):
            p.screenshot(path=f'/tmp/after-{width}.png')
        p.click('[data-view=cards]')
        expect(loc('.document-card')).to_have_count(6)
        fit('cards')
        p.click('[data-view=list]')
        p.fill('#search','통학로')
        count(3)
        p.select_option('#yearFilter','2026')
        count(1)
        loc('#results [data-detail]').first.click()
        expect(loc('#detailDialog')).to_be_visible()
        fit('detail')
        p.keyboard.press('Escape')
        expect(loc('#detailDialog')).to_be_hidden()
        if width<=820:
            p.click('#menuBtn')
            p.click('[data-nav=speeches]')
            expect(loc('#menuBtn')).to_have_attribute('aria-expanded','false')
        else:
            go('speeches')
        p.select_option('#memberFilter',index=1)
        go('reports')
        count(1)
        p.click('[data-action=reset]')
        count(7)
        go('speeches')
        assert p.input_value('#memberFilter')
        go('reports')
        count(7)
        p.fill('#search','ZZ무결과')
        count(0)
        p.click('[data-action=reset]')
        count(7)
        loc('#samplesToggle').check()
        count(11)
        loc('[data-page="2"]').first.click()
        loc('#results [data-fav]').last.click()
        expect(loc('#favCount')).to_have_text('1')
        p.reload()
        go('favorites')
        count(0)
        expect(loc('#favCount')).to_have_text('0')
        loc('#samplesToggle').check()
        count(1)
        expect(loc('#favCount')).to_have_text('1')
        loc('#results [data-fav]').first.click()
        count(0)
        go('speeches')
        p.click('[data-speech-tab=prompt]')
        for m in loc('[data-mode]').all():
            m.click()
            assert p.evaluate('buildPrompt().length')>100
        fit('prompt')
        p.click('[data-action=copyPrompt]')
        p.wait_for_function('async()=>await navigator.clipboard.readText()===buildPrompt()')
        with p.expect_download() as d:
            p.click('[data-action=downloadPrompt]')
        assert d.value.path().read_text(encoding='utf-8-sig')==p.evaluate('buildPrompt()')
        p.goto(base+'prompt-system.html')
        p.fill('#topic','진단테스트')
        for m in loc('[data-mode]').all():
            m.click()
            assert len(p.input_value('#result'))>100
        fit('legacy')
        for button in ['#download','#saveConfig']:
            with p.expect_download() as d:
                p.click(button)
            path=d.value.path()
            assert path.stat().st_size>100
        p.fill('#topic','변경')
        p.set_input_files('#loadConfig',path)
        expect(loc('#topic')).to_have_value('진단테스트')
        p.goto(base+'lookup')
        p.click('form button')
        expect(loc('section')).to_be_visible()
        fit('law')
        p.select_option('#kind','news')
        p.click('form button')
        expect(loc('section')).to_be_visible()
        fit('news')
        p.set_viewport_size({'width':844,'height':width})
        fit('rotate')
        print(width,errors,flush=True)
        if width==390:
            p.set_viewport_size({'width':1440,'height':900})
            p.goto(base+'single-index.html'+'#reports')
            count(7)
            p.evaluate('loadFailed=true;renderResults()')
            p.click('[data-action=retry]')
            count(7)
            expect(loc('#results [data-detail]').first).to_be_visible()
            p.fill('#globalSearch','통학로')
            p.press('#globalSearch','Enter')
            count(3)
            p.goto(base+'single-prompt-system.html')
            assert len(p.input_value('#result'))>100
        p.close()
    assert not errors,errors
    browser.close()
