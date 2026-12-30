# 大数据采集与处理实验8 —— Playwright 综合实践二

- 姓名：张海俊
- 学号：112404150134
- 班级：软件1241

## 实验内容与完成情况

使用 Python 3.11 + Playwright 1.66.1 完成 4 个任务：

1. Locator 四类定位：百度首页 CSS `#kw`、XPath `//*[@id='kw']`、语义化 `get_by_role("button", name="百度一下")` 各命中 1，批量 `locator("a")` 命中 71，前 5 个文本为 `['新闻','hao123','地图','贴吧','视频']`。因部分版本 `#kw` 为隐藏表单项，改用 `wait_for_selector("#kw", state="attached")`。
2. 内容提取：`inner_text()` 取按钮文本、`get_attribute("placeholder")` 取属性、`all_text_contents()` 取 21 项导航文本、`evaluate_all()` 提取 69 条链接及前 3 条 URL。
3. 页面交互：创建本地表单页 `form_demo.html`（文本框、下拉框、复选框、提交按钮及结果区），依次 `fill("zhangsan")`、`select_option(label="上海")`、`check()`、`hover()`、`click()`，结果区输出“提交成功：用户名=zhangsan，城市=上海，已同意协议=true”。
4. 动态渲染与增量爬取：百度图片按渲染尺寸过滤有效大图，滚动前 24 张 → 滚动 3 次后 106 张（增量 82）；电影站 `https://ssr1.scrape.center/` 以 `.el-card` 为单位、用 `seen` 集合去重并等待首条标题变化翻页，共采集 100 条，以 `utf-8-sig` 保存为 `movies.csv`，前 5 条与参考书示例一致。翻页瞬间 `.el-card h2` 短暂为 null，已在 `wait_for_function` 的 JS 谓词中判空修复。

## 目录说明

- `main.py`：完整实验代码（4 个任务）
- `form_demo.html`：任务3 本地表单测试页
- `movies.csv`：任务4 电影增量爬取结果（100 条）
- `大数据采集与处理实验报告-8-张海俊-112404150134.docx`：完整实验报告（含完成情况、问题、名词与代码作用及 5 张真实截图）
