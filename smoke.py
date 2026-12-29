import subprocess
path=subprocess.check_output(["node","-e","import('@sparticuz/chromium').then(async m=>console.log(await m.default.executablePath()))"],text=True).strip()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=path, args=["--disable-gpu"])
    for width in (1366,375):
        page=browser.new_page(viewport={'width':width,'height':850},permissions=['clipboard-read','clipboard-write'])
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.goto('http://127.0.0.1:8765/')
        page.set_default_timeout(4000)
        page.get_by_text('Try turf',exact=False).click()
        page.get_by_text('Review request',exact=False).click()
        draft=page.locator('#draft')
        body=draft.input_value()
        print(width,body[:180],errors)
        assert '[ ] I want' in body and 'payment' not in body and 'Partial teams' in body
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.get_by_text("Open match",exact=True).click()
        page.get_by_text("Join last place").click()
        page.get_by_text("10 of 10 · Full",exact=False).wait_for()
        page.get_by_text("Leave example match").click()
        page.get_by_text("Find teammates",exact=True).click()
        assert draft.input_value()==body
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        body=body.replace('CLIENT QUESTIONS\n','CLIENT QUESTIONS\nPlease clarify the following.\n')
        draft.fill(body+' EDIT')
        page.get_by_text('Copy questions only').click()
        page.get_by_text('Questions copied').wait_for()
        assert page.evaluate('navigator.clipboard.readText()')==body.split('CLIENT QUESTIONS\n')[1].split('\n\nORIGINAL REQUEST')[0]
        page.get_by_text('Copy brief').click()
        page.get_by_text('Draft copied').wait_for()
        assert page.evaluate('navigator.clipboard.readText()')==body+' EDIT'
        page.on('dialog',lambda dialog:dialog.accept())
        page.locator('#input').fill('Include payments. No payments.')
        page.get_by_text('Review request',exact=False).click()
        page.get_by_text('Unclear · 2').wait_for()
        page.wait_for_function("document.querySelector('#draft').value.includes('No payments.')")
        assert '[ ]' not in draft.input_value()
        assert page.locator(".scope").count()==0
        assert not errors,errors
        page.close()
    browser.close()
