# -*- coding: utf-8 -*-
"""
实验七  Playwright 实践（一）—— 基础操作

任务1：Playwright 安装与配置（版本验证 + 内核检查）
任务2：启动浏览器并访问页面（输出标题与 URL）
任务3：无头模式与有头模式对比
任务4：页面截图与页面信息获取（整页截图、元素截图、源码长度）
任务5：浏览器上下文隔离机制验证
任务6：实例：爬取 2020—2026 软科中国大学排名（主榜前 10 名），保存 CSV
"""

import os
import csv
import time
from importlib.metadata import version

# 浏览器内核目录（安装时下载到 D 盘，避免占用 C 盘）
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", r"D:\ms-playwright")

from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BROWSERS_PATH = os.environ["PLAYWRIGHT_BROWSERS_PATH"]
BAIDU_URL = "https://www.baidu.com"


def task1_install_check():
    """任务1：Playwright 安装与配置验证"""
    print("=" * 60)
    print("任务1  Playwright 安装与配置")
    print("=" * 60)
    print("playwright 版本：", version("playwright"))
    print("浏览器内核目录：", BROWSERS_PATH)
    kernels = []
    if os.path.isdir(BROWSERS_PATH):
        kernels = sorted(n for n in os.listdir(BROWSERS_PATH) if n.startswith("chromium"))
    print("已装内核：", kernels if kernels else "未找到，请先执行 playwright install chromium")
    print()


def task2_open_page(p):
    """任务2：启动浏览器并访问页面"""
    print("=" * 60)
    print("任务2  启动浏览器并访问页面")
    print("=" * 60)
    browser = p.chromium.launch(headless=False)   # 有头模式，能看到浏览器窗口
    page = browser.new_page()                     # 在默认上下文中新建页面
    page.goto(BAIDU_URL)
    print("页面标题：", page.title())
    print("当前 URL：", page.url)
    browser.close()
    print()


def task3_headless_compare(p):
    """任务3：无头模式与有头模式对比（同一段代码只改 headless 参数）"""
    print("=" * 60)
    print("任务3  无头模式与有头模式对比")
    print("=" * 60)
    for headless in (True, False):
        t0 = time.time()
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(BAIDU_URL)
        elapsed = time.time() - t0
        mode = "无头模式" if headless else "有头模式"
        print(f"{mode}（headless={headless}） 标题：{page.title()!r} 用时：{elapsed:.2f}s")
        browser.close()
    print("说明：无头模式无窗口、启动快、资源占用少；有头模式显示窗口，便于调试定位。")
    print()


def task4_screenshot_info(p):
    """任务4：页面截图与页面信息获取"""
    print("=" * 60)
    print("任务4  页面截图与页面信息获取")
    print("=" * 60)
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(BAIDU_URL)
    page.wait_for_load_state("networkidle")

    full_png = os.path.join(BASE_DIR, "baidu_full.png")
    page.screenshot(path=full_png, full_page=True)    # 整页截图
    print("整页截图已保存：", full_png)
    print("页面标题：", page.title())
    print("当前 URL：", page.url)
    print("页面源码长度：", len(page.content()))

    btn = page.get_by_role("button", name="百度一下")   # 语义化定位搜索按钮
    print("搜索按钮命中数量：", btn.count())            # 为 0 说明选择器已失效
    if btn.count():
        btn_png = os.path.join(BASE_DIR, "baidu_btn.png")
        btn.first.screenshot(path=btn_png)             # 元素截图
        print("元素截图已保存：", btn_png)
    browser.close()
    print()


def task5_context_isolation(p):
    """任务5：浏览器上下文隔离机制验证"""
    print("=" * 60)
    print("任务5  浏览器上下文隔离机制验证")
    print("=" * 60)
    browser = p.chromium.launch(headless=True)
    ctx1 = browser.new_context()
    ctx2 = browser.new_context()

    page1 = ctx1.new_page()
    page1.goto(BAIDU_URL)
    page1.evaluate("() => { document.cookie = 'user=zhangsan'; }")   # 在 ctx1 手动写入 Cookie

    page2 = ctx2.new_page()
    page2.goto(BAIDU_URL)

    print("ctx1 是否有 user Cookie:", any(c["name"] == "user" for c in ctx1.cookies()))
    print("ctx2 是否有 user Cookie:", any(c["name"] == "user" for c in ctx2.cookies()))
    print("说明：判断隔离是否生效，看手动写入的 user Cookie 有没有跨上下文泄漏，"
          "而不是看 Cookie 列表是否为空（站点会自行写入匿名 Cookie）。")

    ctx1.close()
    ctx2.close()
    browser.close()
    print()


def task6_ranking(p):
    """任务6：爬取 2020—2026 软科中国大学排名（主榜前 10 名）"""
    print("=" * 60)
    print("任务6  爬取 2020—2026 软科中国大学排名（主榜前 10 名）")
    print("=" * 60)
    browser = p.chromium.launch(headless=True)
    all_rows = []
    for year in range(2020, 2027):
        url = f"https://www.shanghairanking.cn/rankings/bcur/{year}"
        rows = None
        for attempt in range(1, 4):                      # 站点偶尔响应慢，失败重试，最多 3 次
            page = browser.new_page()
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_selector("table", timeout=60000)   # 等表格元素出现
                page.wait_for_function("() => document.querySelectorAll('table tbody tr').length > 0",
                                       timeout=60000)            # 等首行有内容
                rows = page.evaluate("""() => Array.from(document.querySelectorAll('table tbody tr')).map(tr => {
                    const td = tr.querySelectorAll('td');
                    const nameCn = td[1].querySelector('.name-cn');
                    return {
                        rank: td[0].innerText.trim(),
                        school: nameCn ? nameCn.innerText.trim() : td[1].innerText.trim().split(/\\s+/)[0],
                        region: td[2].innerText.trim(),
                        type: td[3].innerText.trim(),
                        score: td[4].innerText.trim()
                    };
                })""")
                page.close()
                break
            except Exception as e:
                print(f"  {year} 年第 {attempt} 次访问失败（{type(e).__name__}），重试...")
                page.close()
                time.sleep(2)
        if not rows:
            print(f"  {year} 年多次访问失败，跳过")
            continue
        for r in rows[:10]:
            all_rows.append([year, r["rank"], r["school"], r["region"], r["type"], r["score"]])
        print(f"{year} 年提取 {len(rows)} 条，前 3 名：", [(r["rank"], r["school"]) for r in rows[:3]])
    browser.close()

    csv_path = os.path.join(BASE_DIR, "软科中国大学排名2020-2026.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["年份", "排名", "学校名称", "地区", "类型", "总分"])
        w.writerows(all_rows)
    print("共保存", len(all_rows), "条到", csv_path)
    print("2026 年前 10 名：")
    for r in [x for x in all_rows if x[0] == 2026]:
        print("  ", r[1], r[2], r[3], r[4], r[5])
    print()


def main():
    with sync_playwright() as p:
        task1_install_check()
        task2_open_page(p)
        task3_headless_compare(p)
        task4_screenshot_info(p)
        task5_context_isolation(p)
        task6_ranking(p)


if __name__ == "__main__":
    main()
