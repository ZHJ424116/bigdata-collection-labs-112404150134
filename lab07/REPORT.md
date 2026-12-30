# 大数据采集与处理实验7 —— Playwright 基础操作

- 姓名：张海俊
- 学号：112404150134
- 班级：软件1241

## 实验内容与完成情况

使用 Python 3.11 + Playwright 1.66.1（Chromium 内核目录 `D:\ms-playwright`）完成 6 个任务：

1. 环境安装与版本验证：`pip install playwright`、`playwright install chromium`、`playwright --version`（Version 1.66.1）、`playwright install --list`。
2. 页面基本访问：访问百度首页并输出标题与 URL。
3. 有头 / 无头模式对比：分别以 `headless=True` 与 `headless=False` 运行，均输出标题“百度一下，你就知道”，本次运行用时 9.29s 与 3.66s。
4. 页面截图：生成整页截图 `baidu_full.png` 与搜索按钮截图 `baidu_btn.png`；按钮定位使用语义化 `get_by_role("button", name="百度一下")`，页面源码长度 716742。
5. 浏览器上下文隔离：两个独立 context 分别设置 Cookie，验证互不干扰。
6. 软科中国大学排名爬取：依次访问 `https://www.shanghairanking.cn/rankings/bcur/2020` 至 `/2026`，用 `wait_for_selector("table")`、`wait_for_function` 等待表格渲染，再用 `page.evaluate()` 提取排名、学校、地区、类型、总分，每年取主榜前 10 名，共 70 条保存为 `软科中国大学排名2020-2026.csv`（utf-8-sig）；2024 年页面首次访问超时，自动重试后成功。

## 目录说明

- `main.py`：完整实验代码（6 个任务）
- `baidu_full.png`、`baidu_btn.png`：任务4 真实页面截图
- `软科中国大学排名2020-2026.csv`：任务6 采集结果（70 条）
- `大数据采集与处理实验报告-7-张海俊-112404150134.docx`：完整实验报告（含完成情况、问题、知识点与 6 张真实运行截图）
