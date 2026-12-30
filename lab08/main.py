# -*- coding: utf-8 -*-
"""实践8 Playwright 综合实践二：元素定位、交互与动态数据抓取

任务一：Locator 定位器专项练习（CSS / XPath / 语义化 / 批量定位）
任务二：内容提取专项练习（inner_text / get_attribute / all_text_contents / evaluate_all）
任务三：页面交互操作练习（本地表单：输入、下拉、勾选、悬停、点击、提交）
任务四：动态 JS 渲染页面爬取 + CSV 保存（百度图片滚动加载、电影站增量爬取）
"""
import csv
import os
import random
from pathlib import Path

# 浏览器内核位于 D 盘时，需要先指定目录（与安装时保持一致）
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", r"D:\ms-playwright")
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
BAIDU = "https://www.baidu.com/"
FORM_PAGE = (BASE_DIR / "form_demo.html").as_uri()
IMAGE_PAGE = "https://image.baidu.com/search/index?tn=baiduimage&word=风景"
MOVIE_PAGE = "https://ssr1.scrape.center/"


def task1_locator(page):
    """任务一：四类定位方式，用 count() 验证命中数量"""
    print("=" * 60)
    print("任务一：Locator 定位器专项练习")
    page.goto(BAIDU, wait_until="domcontentloaded")
    # 百度首页部分版本中 #kw 为隐藏表单项，用 attached 等待其挂载即可
    page.wait_for_selector("#kw", state="attached")

    kw_css = page.locator("#kw")
    print("CSS 命中：", kw_css.count())

    kw_xpath = page.locator("xpath=//*[@id='kw']")
    print("XPath 命中：", kw_xpath.count())

    btn = page.get_by_role("button", name="百度一下")
    print("语义化命中：", btn.count())

    links = page.locator("a")
    print("批量命中：", links.count())
    print("前 5 个文本：", links.all_text_contents()[:5])


def task2_extract(page):
    """任务二：文本、属性、批量数据三类提取方法"""
    print("=" * 60)
    print("任务二：内容提取专项练习")
    page.goto(BAIDU, wait_until="domcontentloaded")
    page.wait_for_selector("#kw", state="attached")

    print("按钮文本：", page.get_by_role("button", name="百度一下").inner_text())
    print("placeholder：", page.locator("#kw").get_attribute("placeholder"))
    print("导航文本：", page.locator("#s-top-left a").all_text_contents())

    hrefs = page.locator("a[href]").evaluate_all("els => els.map(e => e.href)")
    print("链接数量：", len(hrefs), "前 3 个：", hrefs[:3])


def task3_interaction(page):
    """任务三：本地表单页的输入、下拉、勾选、悬停、点击与提交"""
    print("=" * 60)
    print("任务三：页面交互操作练习")
    page.goto(FORM_PAGE, wait_until="domcontentloaded")

    page.locator("#username").fill("zhangsan")
    print("输入框值：", page.locator("#username").input_value())

    page.locator("#city").select_option(label="上海")
    print("下拉选中值：", page.locator("#city").input_value())

    page.locator("#agreement").check()
    print("复选框状态：", page.locator("#agreement").is_checked())

    page.locator("#submit").hover()
    page.locator("#submit").click()
    page.wait_for_function("() => document.querySelector('#result').innerText.trim().length > 0")
    print("提交结果：", page.locator("#result").inner_text())


def count_imgs(pg):
    """按实际渲染尺寸统计有效大图，过滤图标与 logo"""
    return pg.evaluate("""() => Array.from(document.querySelectorAll('img'))
        .filter(i => i.naturalWidth >= 200 && i.naturalHeight >= 150).length""")


def task4_dynamic(page):
    """任务四：滚动加载 + 增量爬取 + CSV 保存"""
    print("=" * 60)
    print("任务四：动态 JS 渲染页面爬取 + CSV 保存")

    # 1) 百度图片滚动加载
    page.goto(IMAGE_PAGE, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    before = count_imgs(page)
    for _ in range(3):
        page.mouse.wheel(0, 1500)
        page.wait_for_timeout(2000)
    after = count_imgs(page)
    print("滚动前", before, "滚动后", after, "增量", after - before)

    # 2) 电影站增量爬取（.el-card 为一张卡片）
    page.goto(MOVIE_PAGE, wait_until="networkidle")
    page.wait_for_selector(".el-card h2", timeout=20000)

    movies, seen = [], set()
    while True:
        cards = page.locator(".el-card")
        for i in range(cards.count()):
            c = cards.nth(i)
            name = c.locator("h2").inner_text().strip()
            score = c.locator("p.score").inner_text().strip()
            if name not in seen:
                seen.add(name)
                movies.append([name, score])

        nxt = page.locator(".el-pagination .btn-next")
        if nxt.count() == 0 or not nxt.is_enabled():
            break

        first = page.locator(".el-card h2").first.inner_text().strip()
        nxt.click()
        # 翻页瞬间首条标题可能短暂为 null，需先判空再比较，避免 TypeError
        page.wait_for_function(
            """prev => {
                const el = document.querySelector('.el-card h2');
                return !!el && el.innerText.trim() !== prev;
            }""",
            arg=first, timeout=15000)

    csv_path = BASE_DIR / "movies.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["书名", "评分"])
        writer.writerows(movies)
    print("共采集", len(movies), "条，已保存至", csv_path)
    for m in movies[:5]:
        print(" ", m[0], m[1])


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(viewport={"width": 1366, "height": 768})
        task1_locator(page)
        task2_extract(page)
        task3_interaction(page)
        task4_dynamic(page)
        browser.close()


if __name__ == "__main__":
    main()
