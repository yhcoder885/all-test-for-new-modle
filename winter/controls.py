"""运行 python controls.py 入口.html 输出目录 执行 390×844 离线交互与手势测试。
追加 --r16 可单独进行 360×800 主片抽帧、接管与手势测试。
使用浏览器触摸模拟，事件之间推进游戏时钟并按需绘图。时间不表示真实帧速。
若无头浏览器未派发 visibilitychange，页面冻结恢复将显示为失败，须另查实机。
"""
from shoot import *
from contextlib import contextmanager
import traceback


def controls(pg, out, r16_only=False, independent=False):
    pg.set_default_timeout(40000 if independent else 14500)
    details=[]
    def log(label, result, data=None):
        entry=dict(label=label, passed=bool(result), data=data)
        details.append(entry)
        print('PASS' if result else 'FAIL', label, data if data is not None else '', flush=True)
        (out/'controls.json').write_text(json.dumps(details, ensure_ascii=False, indent=2))
    js=pg.evaluate
    def expect(label, expr, value=None):
        log(label,js('()=>!!('+expr+')'),js('()=>('+value+')') if value else None)
    def tap_node(loc):
        if not independent:return loc.tap()
        loc.wait_for(state='visible')
        loc.scroll_into_view_if_needed()
        box=loc.bounding_box()
        q=dict(x=box['x']+box['width']*.5,y=box['y']+box['height']*.5,id=1)
        raw=pg.context.new_cdp_session(pg)
        raw.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[q]))
        raw.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        raw.detach()
    def tap(label):
        tap_node(pg.locator('button[aria-label="'+label+'"]').first)
    def snap(name,delta=.2):
        shot(pg,'t+='+str(delta)+',draw(.05)',out/(name+'.jpg'))
    def advance(delta):
        js('(v)=>{t+=v;draw(.05)}',delta)
    @contextmanager
    def test(name):
        try:
            yield
        except Exception as e:
            log(name,False,str(e)[:650])
            print(traceback.format_exc()[-700:],flush=True)
            for _ in range(3):
                if js('()=>mode==="walk"&&sheet.hidden&&!photo'): break
                pg.keyboard.press("Escape")
    def seek(dest):
        tap('地图')
        for _ in range(7):
            if dest in pg.locator('#placeName').inner_text(): break
            tap('下一处')
        if dest not in pg.locator('#placeName').inner_text():raise RuntimeError('地图未选中 '+dest)
        tap('到这里')
        js('()=>{step(0);selectWindows();prompts()}')
    def action(key):
        expect('R17 抵达 '+key,'mode==="walk"&&nearPlace?.id==="'+key+'"&&!ctxButton.hidden',
               '[user.toArray(),nearPlace?.id,ctxButton.textContent]')
        if js('()=>nearPlace?.id')!=key: raise RuntimeError('交互按钮与预期不符')
        pg.locator('#action').tap()

    expect('离线触摸环境','touch&&!navigator.onLine','[innerWidth,innerHeight,devicePixelRatio,view.width,view.height,mode]')
    if r16_only:
        # 按实际触屏点击开始，离散推进主片取帧，42 秒后由作品自己交回控制。
        shot(pg,'draw(0)',out/'intro.jpg')
        pg.screenshot(path=out/'intro-ui.jpg',quality=95)
        intro=js('()=>[cam.fov,cam.aspect,cam.position.toArray(),cam.quaternion.toArray()]')
        tap_node(pg.locator('#start'))
        for i,sec in enumerate([0,3.6,6,11,13.5,17.4,22,28,31,33,34,35,36.8,39,41,42,42.3]):
            shot(pg,'t='+str(sec)+',draw(.05)',out/f'film-{i:02d}-{sec}.jpg')
            if i==0:
                film=js('()=>[cam.fov,cam.aspect,cam.position.toArray(),cam.quaternion.toArray()]')
                log('开始前后视场角、位置和旋转相符',intro==film,[intro,film])
        expect('R16 影片自然接管步行','mode==="walk"&&!paused&&safe(user.x,user.z)','[t,user.toArray(),cam.fov]')
    else:
        with test('播放、暂停、跳过'):
            pg.locator('#start').tap()
            expect('开始播放','mode==="film"')
            tap('暂停')
            expect('暂停','paused')
            tap('继续')
            expect('继续','!paused')
            tap('跳过')
            expect('跳过后步行','mode==="walk"&&!paused&&safe(user.x,user.z)','[t,user.toArray()]')
        with test('初次拆信'):
            seek('红邮筒')
            action('mail')
            advance(1)
            expect('初次任务信','stylePanel==="letter"&&stamps.size===0','stylePanel')
            tap('展开地图')
            expect('信件指向车站','stylePanel==="map"&&$("placeName").textContent.includes("车站")')
            pg.locator('#close').tap()

        with test('登车及鸣笛'):
            seek('雪松车站')
            action('rail')
            expect('登车','mode==="ride"&&stamps.has("rail")')
            snap('rail',3.25)
            tap('鸣笛')
            expect('鸣笛触发','Math.abs(rideCool-t)<.001','hint.textContent')
            tap('鸣笛')
            expect('短时禁止重复鸣笛','hint.textContent.includes("蓄压")')
            tap('下车')
            expect('返回月台','mode==="walk"&&distTo(point("rail"))<4.25')
        for name,key,event,delta,observe in [
            ('镜湖栈桥','ice','lantern',2.4,'floating.some(f=>f.g.visible)'),
            ('钟楼','bell','bell',.42,'Math.abs(bronzeBell.rotation.z)>.001'),
            ('热饮摊','cocoa','cocoa',1.1,'hotMug.visible'),
            ('雪人','friend','friend',1.01,'bowHat.position.y>snowFriends[0].y+.11'),
            ('星光广场','tree','tree',1.45,'rise.value<14.9')]:
            with test(name):
                seek(name)
                action(key)
                snap(key,delta)
                expect('R17 '+name+' 状态与模型变化','Math.abs(t-events.'+event+'-'+str(delta)+')<.001&&'+observe,'[t,events.'+event+','+observe+',[...stamps]]')
        with test('完整集邮与祝福'):
            expect('三枚邮戳','stamps.size===3','[...stamps]')
            seek('红邮筒')
            action('mail')
            snap('mail',.47)
            advance(.48)
            field=pg.locator('input[aria-label="给自己的祝福"]')
            field.fill('愿你在每个雪夜都能平安归家')
            field.press('m')
            expect('输入时屏蔽地图和视角键','stylePanel==="letter"&&mode==="walk"')
            field.fill('愿你在每个雪夜都能平安归家')
            tap('封存祝福')
            expect('封存祝福回到广场','sent&&postText.includes("平安归家")&&nearPlace?.id==="tree"','[postText,nearPlace?.id]')
        with test('相机导出'):
            advance(4.63)
            tap('拍照')
            tap('＋')
            expect('拍照变焦','photo&&zoomLens>1')
            pg.locator('#shotButton').tap()
            advance(.03)
            expect('生成明信片','stylePanel==="photo"&&$("snapImage").src.startsWith("data:image/jpeg")')
            with pg.expect_download(timeout=10000) as dl:
                pg.locator('a.save').tap()
            fp=out/'postcard.jpg'
            dl.value.save_as(fp)
            data=fp.read_bytes()
            log('实际保存 JPEG',data[:2]==bytes([255,216]) and data[-2:]==bytes([255,217]) and len(data)>3000,
                [len(data),js('()=>[$("snapImage").naturalWidth,$("snapImage").naturalHeight]')])
            pg.locator('#close').tap()
            tap('结束取景')
            expect('退出取景恢复视角','!photo&&mode==="walk"&&sheet.hidden')
        def draw_heart(name):
            tap('设置')
            tap('咖啡馆窗边')
            advance(.22)
            action('mist')
            snap(name,.75)
            expect('雾窗在玻璃上记录心形','t-writeTime<1.01&&mistCenter.value.distanceTo(currentWindow.center)<.01','[mistCenter.value.toArray(),mistAge.value]')
        with test('雾窗'):
            draw_heart('heart')
        with test('短片和重映'):
            old=js('()=>user.toArray()')
            tap('设置')
            pg.locator('button[aria-label^="近景短片"]').tap()
            expect('播放近景','mode==="detail"')
            tap('跳过')
            log('近景返回原点',js('()=>mode==="walk"') and js('()=>user.toArray()')==old)
            tap('设置')
            tap('重映序幕')
            expect('重映序幕','mode==="film"&&t===0')
            tap('跳过')
            expect('重映保留邮戳与祝福','stamps.size===3&&sent&&mode==="walk"','[[...stamps],postText]')
            draw_heart('heart-replay')
        with test('偏好设置'):
            tap('设置')
            tap('大雪')
            tap('省电')
            tap('蹲下')
            tap('关灯')
            pg.locator('input[aria-label="音乐"]').press('End')
            expect('天气、画质、灯光、音量和姿势','sceneWeather===2&&chosenQuality==="low"&&kneel&&!cafeSwitch&&musicVol===1')
            tap('晴夜')
            tap('精细')
            tap('站立')
            tap('点亮')
            expect('晴夜、精细、站立和点灯','sceneWeather===0&&chosenQuality==="high"&&!kneel&&cafeSwitch')
            pg.locator('#close').tap()
    cdp=pg.context.new_cdp_session(pg)
    def touch(typ,*pts):
        cdp.send('Input.dispatchTouchEvent',{'type':'touch'+typ,'touchPoints':[dict(x=x,y=y,id=i+1) for i,(x,y) in enumerate(pts)]})
    with test('R16 双指轨道'):
        tap('水晶球')
        before=js('()=>[orbit.a,orbit.r,target.x]')
        touch('Start',(122,338))
        touch('Move',(146,345))
        touch('Start',(146,345),(224,345))
        touch('Move',(96,338),(295,328))
        touch('Move',(112,356),(311,346))
        touch('End')
        pg.wait_for_function("pointers.size===0")
        after=js('()=>[orbit.a,orbit.r,target.x]')
        log('R16 单指旋转、双指缩放与平移',all(abs(v-w)>.00001 for v,w in zip(before,after)),[before,after])
        touch('Start',(106,343))
        touch('Move',(149,363))
        touch('End')
        expect('R16 抬手再触不会残留指针','pointers.size===0&&mode==="orbit"&&visualViewport.scale===1','[pointers.size,orbit.a,orbit.r]')
        # 极端推拉，在不中断渲染上下文的情况下分别触发远近限位。
        for h in [1,-1]:
            pg.mouse.move(180,400)
            pg.mouse.wheel(0,h*6200)
            pg.wait_for_function("orbit.r>=215.7" if h>0 else "orbit.r<=1.31")
            expect('R16 缩放限位','orbit.r>=1.3&&orbit.r<=215.81&&visualViewport.scale===1&&target.length()<43','[orbit.r,target.toArray()]')
        tap('步行')
    with test('R16 行走与转向'):
        seek('星光广场')
        bbox=pg.locator('#pad').bounding_box()
        x,y=bbox['x']+56,bbox['y']+56
        before=js('()=>[user.z,yaw]')
        touch('Start',(x,y))
        touch('Move',(x,y-41))
        touch('Start',(x,y-41),(285,322))
        touch('Move',(x,y-41),(339,332))
        # CDP 的 move 可以合并到下一次合成，等页面实际收到该帧再取值。
        js('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
        js('()=>{for(let i=0;i<15;i++)step(1/60)}')
        after=js('()=>[user.z,yaw]')
        log('R16 同时走动环顾',all(abs(v-w)>.00001 for v,w in zip(before,after)),[before,after])
        touch('End')
        expect('R16 松开摇杆复位','pointers.size===0&&joy.length()===0','[pointers.size,joy.toArray()]')
        w,h=pg.viewport_size.values()
        pg.set_viewport_size(dict(width=h,height=w))
        pg.wait_for_function('cam.aspect>1')
        snap('landscape')
        expect('R16 横屏','view.width>view.height&&mode==="walk"','[view.width,view.height]')
        pg.set_viewport_size(dict(width=w,height=h))
        pg.wait_for_function('cam.aspect<1')
        snap('portrait')
        expect('R16 竖屏','view.width<view.height&&!renderer.getContext().isContextLost()','[view.width,view.height]')
    with test('R16 页面冻结恢复'):
        if independent:
            from lifecycle import check
            life=check(pg)
            (out/'life.json').write_text(json.dumps(life))
            before,hidden,shown=life
            log('R16 页面冻结恢复',hidden['visible']=='hidden' and hidden['game'][0:4]==[False,0,0,'suspended'] and shown['game'][0:5]==[False,0,0,'running',False] and shown['visible']=='visible' and ['freeze','hidden'] in shown['events'] and ['resume','hidden'] in shown['events'],life)
        else:
            freeze_probe(pg,js,cdp,expect)
    total=len(details)
    failed=[x['label'] for x in details if not x['passed']]
    print('TOTAL',total,'FAIL',failed,flush=True)
    return not failed

def freeze_probe(pg,js,cdp,expect):
        js("""()=>{window.life=[];document.addEventListener('visibilitychange',()=>life.push(document.visibilityState));}""")
        pg.keyboard.down('w')
        cdp.send("Page.setWebLifecycleState",dict(state='frozen'))
        cdp.send("Page.setWebLifecycleState",dict(state='active'))
        pg.keyboard.up('w')
        js('()=>new Promise(r=>setTimeout(r,200))')
        expect('R16 页面冻结恢复','life.includes("hidden")&&!document.hidden&&pointers.size===0&&joy.length()===0&&!renderer.getContext().isContextLost()&&(!audio||audio.state==="running")','[life,audio?.state,t]')


if __name__=='__main__':
    entry,folder=sys.argv[1:3]
    out=Path(folder)
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=launch(p)
        try:
            r16_only='--r16' in sys.argv
            pg=page(browser,entry,*((360,800) if r16_only else (390,844)))
            if '--sequence' in sys.argv:
                pg.screenshot(path=out/'welcome.jpg',quality=96,timeout=65000)
            success=controls(pg,out,r16_only)
            if '--sequence' in sys.argv:
                pg.evaluate('()=>{muted=false;chosenQuality="auto";sceneWeather=weatherBlend=1;cafeSwitch=true;resize();play()}')
                for i,sec in enumerate([0,1.89,3.05,4.71,7.6,9.83,13.18,17.41,19.6,22.31,25.6,28.7,30.7,33.8,36.15,38.4,41.8,42]):
                    shot(pg,'t='+str(sec)+',draw(.05)',out/f'film-{i:02d}.jpg')
                print('VERTICAL',pg.evaluate('()=>[mode,safe(user.x,user.z),contextGL.getError(),renderer.info.memory,navigator.onLine]'),flush=True)
        finally:
            browser.close()
    raise SystemExit(0 if success else 1)
