import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
base="http://127.0.0.1:8000"
for attempt in range(30):
    try:
        with urlopen(base+"/healthz/",timeout=2) as r:
            if r.status==200: break
    except OSError: time.sleep(1)
else: raise RuntimeError("Server not ready")
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in [(390,844),(1440,900)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        assert page.goto(base+"/").status==200
        assert page.locator("body").inner_text().find("Sculpt")>=0
        assert page.goto(base+"/p/demo-sculpt/").status==200
        assert page.goto(base+"/cart/").status==200
        assert page.goto(base+"/login/").status==200
        assert not errors,errors
        page.close()
    browser.close()
