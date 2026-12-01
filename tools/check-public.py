from pathlib import Path
import json, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',8765),Quiet)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    browser=p.chromium.launch()
    for viewport in [{'width':1440,'height':1000},{'width':390,'height':844}]:
        context=browser.new_context(viewport=viewport)
        page=context.new_page()
        errors=[]; requests=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('request',lambda request:requests.append(request.url))
        page.goto('http://127.0.0.1:8765/#forms')
        page.wait_for_selector('#public-session-notice')
        page.wait_for_function("document.querySelector('#forms-panel input, #forms-panel button') !== null")
        assert page.locator('#cloud-bar').count()==0
        assert page.evaluate('window.ScholarSync.status().user') is None
        assert page.evaluate("window.ScholarStorage.getItem('scholar-cases-v1')") is None
        for tab in ['calculator','calendar','cases','certificates','laws','guides','ama','checkup','health','iarc','maternal','customize','wordle']:
            page.evaluate("(tab)=>{location.hash=tab}",tab)
            page.wait_for_timeout(700)
            panel=page.locator('#'+tab+'-panel')
            if panel.count():
                assert panel.is_visible(),tab
                assert not panel.evaluate('(el)=>el.inert'),tab
        page.evaluate("location.hash='cases'")
        page.wait_for_selector('#ct-add')
        page.locator('#ct-add').click()
        page.locator('#ct-name').fill('公開版測試')
        page.locator('#ct-followupPeriod').select_option('AM')
        page.locator('#ct-save').click()
        page.wait_for_function("JSON.parse(window.ScholarStorage.getItem('scholar-cases-v1') || '{}').records?.some(row=>row.name==='公開版測試')")
        page.wait_for_function("!document.querySelector('#ct-editor').open")
        assert '私人雲端' not in page.locator('#cases-panel').inner_text()
        page.evaluate("window.ScholarStorage.setItem('public-check','temporary')")
        page.reload()
        page.wait_for_selector('#public-session-notice')
        assert page.evaluate("window.ScholarStorage.getItem('public-check')") is None
        assert not any('firebase' in url or 'firestore' in url or 'identitytoolkit' in url for url in requests)
        assert not errors,errors
        print('PASS',viewport)
        for path in ['epi-pbl/index.html','epi-pbl/review.html']:
            page.goto('http://127.0.0.1:8765/'+path)
            page.wait_for_selector('#public-session-notice')
            assert page.evaluate("Array.from(document.querySelectorAll('[data-k]')).filter(el=>el.matches('input,textarea')).every(el=>!el.value)")
            assert page.locator('[data-cloud-seed]').count()==0
        assert not errors,errors
        context.close()
    browser.close()
server.shutdown()
