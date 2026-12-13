from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in [390]:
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
  def go(n):
   p.evaluate('n=>location.hash=n',n);p.wait_for_timeout(220)
  p.click('#menuBtn');p.click('a[data-nav][href="#speeches"]');p.wait_for_timeout(250)
  print('menu',p.get_attribute('#menuBtn','aria-expanded'))
  print(p.locator('#memberFilter option').count())
  p.select_option('#memberFilter',index=1);go('reports')
  print('hidden',p.inner_text('#resultCount'),p.locator('#memberFilter').count())
  p.locator('#samplesToggle').evaluate('e=>e.click()');p.wait_for_timeout(220)
  print(p.evaluate('filtered().map(d=>d.sample)'))
  p.locator('[data-page="2"]').first.click()
  p.locator('#results [data-fav]').last.click()
  p.reload();p.wait_for_timeout(250);go('favorites')
  print('fav',p.inner_text('#favCount'),p.inner_text('#resultCount'))
