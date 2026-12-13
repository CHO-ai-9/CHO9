from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in [360,390,768,1024,1440]:
  p=b.new_page(viewport={'width':w,'height':844})
  p.set_default_timeout(2000)
  def serve(r):
   f=r.request.url.split('/')[-1]
   if f in ('index.html','prompt-system.html'):r.fulfill(path=f,content_type='text/html; charset=utf-8')
   else:print('blocked');r.abort()
  p.route('**/*',serve)
  p.on('pageerror',lambda e:print('error',e))
  def width():return p.evaluate('document.documentElement.scrollWidth-innerWidth')
  def go(name):
   p.evaluate('n=>location.hash=n',name);p.wait_for_timeout(180)
  def count():return p.inner_text('#resultCount')
  p.goto('https://local.test/index.html')
  print(w,width(),end=' ')
  for n in p.evaluate('Object.keys(names)'):
   go(n);print(n,width(),end=' ')
  go('reports')
  print(count(),end=' ')
  p.fill('#search','통학로');print(count(),end=' ')
  p.select_option('#yearFilter','2026');print(count(),end=' ')
  p.locator('#results [data-detail]').first.click();print('detail',width(),end=' ');p.keyboard.press('Escape')
  p.locator('#results [data-fav]').first.click()
  p.reload();p.wait_for_timeout(220);print('saved',p.inner_text('#favCount'),end=' ')
  p.locator('#samplesToggle').evaluate('e=>e.click()');p.wait_for_timeout(200);print('all',count(),end=' ')
  p.evaluate("id=>document.querySelector('[data-fav=\"'+id+'\"]').click()",p.evaluate("items.find(d=>d.sample).id")) if p.evaluate("!!document.querySelector('[data-fav=\"'+items.find(d=>d.sample).id+'\"]')") else None
  print('fav',p.inner_text('#favCount'),end=' ')
  go('speeches');p.click('[data-speech-tab=prompt]')
  for m in p.locator('[data-mode]').all():m.click();print(p.evaluate('buildPrompt().length'),end=' ')
  p.goto('https://local.test/prompt-system.html');print('old',width(),end=' ')
  p.fill('#topic','진단테스트')
  for m in p.locator('[data-mode]').all():m.click();print(len(p.input_value('#result')),end=' ')
  with p.expect_download() as d:p.click('#download')
  print('txt',d.value.failure())
  p.close()
