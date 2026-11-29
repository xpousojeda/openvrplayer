# Run after npm run build; requires Python Playwright, Chromium and ffmpeg.
import pathlib, tempfile, subprocess, threading, functools, http.server, shutil, os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    dest=pathlib.Path(temp)/'openvr-player'; shutil.copytree(root/'dist',dest)
    clip=dest/'test.mp4'; subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','testsrc2=size=640x320:rate=24','-t','4','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(clip)],check=True)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=temp)); threading.Thread(target=server.serve_forever,daemon=True).start(); url=f'http://127.0.0.1:{server.server_port}/openvr-player/'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
        page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url); page.wait_for_function('navigator.serviceWorker.controller !== null',timeout=15000); assert page.evaluate('document.documentElement.scrollWidth === innerWidth'); print('PASS subpath, mobile layout, service worker')
        page.click('#demoBtn');page.wait_for_timeout(600);assert page.locator('#viewer').is_visible();assert page.locator('#centerStatus').inner_text()==''
        def capture(): return page.locator('#canvas').screenshot()
        before=capture();page.mouse.move(190,410);page.mouse.down();page.mouse.move(320,410,steps=5);page.mouse.up();page.wait_for_timeout(250);assert capture()!=before;print('PASS WebGL demo and drag')
        page.select_option('#projection','180-sbs',force=True);page.select_option('#eye','1',force=True);page.wait_for_timeout(200);assert capture()!=before;page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(200);assert page.locator('#canvas').bounding_box()['width']==844;print('PASS projection selection, eye selection, landscape')
        page.locator('#canvas').tap(position={'x':400,'y':180});page.locator('#canvas').tap(position={'x':400,'y':180}) if 'hiddenControls' in (page.locator('#overlay').get_attribute('class') or '') else None
        page.click('#back',force=True);page.locator('#url').fill(url+'test.mp4');page.click('#loadBtn');page.wait_for_function('document.querySelector("video").videoWidth === 640',timeout=10000);page.wait_for_function('document.querySelector("video").currentTime > .2');assert page.locator('#centerStatus').inner_text()=='';print('PASS direct MP4 playback')
        page.evaluate('document.querySelector("#back").click()');page.locator('#file').set_input_files(str(clip));page.wait_for_function('document.querySelector("video").videoWidth === 640');page.wait_for_function('document.querySelector("video").currentTime > .2');print('PASS local MP4 playback')
        page.evaluate('document.querySelector("#back").click()');page.click('#demoBtn');page.evaluate('Object.defineProperty(window,"DeviceOrientationEvent",{configurable:true,value:class {static requestPermission(){return Promise.resolve("denied")}}})');page.click('#gyro',force=True);page.wait_for_function('document.querySelector("#centerStatus").textContent.includes("denied")');print('PASS motion permission-denial fallback')
        page.evaluate('document.querySelector("#back").click()');page.context.set_offline(True);page.reload();page.wait_for_selector('#demoBtn');page.click('#demoBtn');page.wait_for_timeout(200);assert page.locator('#viewer').is_visible();print('PASS offline application and demo');assert not errors,errors;browser.close()
    server.shutdown()
