"""Run the report offline and capture its actual final views."""
import base64,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path("results").resolve()
d=json.loads((root/"study.json").read_text())
print("STUDY_NUMBERS "+json.dumps({"decomposition":d["decomposition"],"missing":d["missing"]}),flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for device,w,h in [("desktop",1366,900),("mobile",390,844)]:
        page=browser.new_page(viewport={"width":w,"height":h})
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.route("http**/*",lambda route:route.abort())
        page.goto((root/"report.html").as_uri())
        expect(page.locator("#verdict")).to_have_text("$4.41 control / $5.02 test")
        for view in ("overview","days","sensitivity"):
            page.locator(f'[data-view="{view}"]').click()
            expect(page.locator(".view:not([hidden])")).to_have_count(1)
            if view=="overview":
                expect(page.locator("#waterfall rect")).to_have_count(3)
                if device=="mobile":
                    assert not page.locator("#efficiency table").is_visible()
                    page.locator("#efficiency summary").click()
                    assert page.locator("#efficiency table").is_visible()
                    page.locator("#efficiency summary").click()
                assert "20,804" in page.locator("#headline").inner_text()
            if view=="days":
                expect(page.locator("#window-summary")).to_contain_text("15,161")
                page.locator("#day").select_option("2019-08-05")
                expect(page.locator("#day-detail")).to_contain_text("Incomplete")
                labels=page.locator("#daily-chart text[text-anchor=middle]").evaluate_all("(els) => els.map(e => e.getBoundingClientRect().toJSON())")
                assert all(a["right"]<=b["left"]+1 for a,b in zip(labels,labels[1:])), labels
                expect(page.locator("#day-detail")).to_contain_text("768")
                page.locator("#metric").select_option("spend")
                expect(page.locator("#day-detail")).to_contain_text("$1,835.00")
                page.locator("#metric").select_option("purchases")
                page.locator("#from").select_option("2019-08-01")
                page.locator("#to").select_option("2019-08-05")
                expect(page.locator("#window-summary")).to_contain_text("4 complete dates")
                page.locator("#metric").select_option("cost_per_purchase")
                page.locator("#to").select_option("2019-08-30")
                expect(page.locator("#window-summary")).to_contain_text("$4.41")
                page.locator("#metric").select_option("purchases")
                page.locator("#day").select_option("2019-08-01")
                page.locator("#next-day").click()
                expect(page.locator("#day")).to_have_value("2019-08-02")
                page.locator("#days details summary").click()
                page.locator("#next-page").click()
                assert not page.locator("#prev-page").is_disabled()
                page.locator("#prev-page").click()
                page.locator("#days details summary").click()
            if view=="sensitivity":
                page.locator("#tie").click()
                expect(page.locator("#missing-value")).to_have_text("476")
                expect(page.locator("#missing-note")).to_contain_text("Purchase totals tie")
                expect(page.locator("#missing-bound")).to_contain_text("no nonnegative count")
                page.locator("#missing-number").fill("0")
                page.locator("#missing-number").press("Tab")
                expect(page.locator("#missing-note")).to_contain_text("Test has 476 more purchases")
                page.locator("#omit").select_option("2019-08-02")
                q=next(x for x in d["omission"] if x["date"]=="2019-08-02")
                expect(page.locator("#omit-metrics")).to_contain_text(f'{abs(round(q["purchases"])):,}')
                page.locator("#tie").click()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
            assert not errors,errors
            page.evaluate("document.activeElement.blur();window.scrollTo(0,0)")
            shot=page.screenshot(full_page=True,type="jpeg",quality=85)
            (root/f"study_{device}_{view}.jpg").write_bytes(shot)
            encoded=base64.b64encode(shot).decode()
            for i in range(0,len(encoded),6000):
                print(f"CAMPAIGN_SHOT_{device}_{view}_{i//6000} "+encoded[i:i+6000],flush=True)
        page.close()
    browser.close()
print("CAMPAIGN_BROWSER_PASS")
