import json
from playwright.sync_api import sync_playwright

requests_log = []

def on_request(request):
    if request.resource_type in ("xhr", "fetch"):
        requests_log.append({
            "url": request.url,
            "method": request.method,
            "post_data": request.post_data,
        })

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.on("request", on_request)
    page.goto("https://www.amac.org.cn/sjtj/datastatistics/fundsalesindustrydata/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(3000)
    print("=== initial page load requests ===")
    print(json.dumps(requests_log, ensure_ascii=False, indent=2))

    # dump page HTML structure for the query form
    html = page.content()
    with open("data/page_initial.html", "w", encoding="utf-8") as f:
        f.write(html)

    browser.close()
