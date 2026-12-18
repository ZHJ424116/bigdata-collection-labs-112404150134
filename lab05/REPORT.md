# 大数据采集与处理实验5 —— Scrapy 框架实践

- 姓名：张海俊
- 学号：112404150134
- 班级：软件1241

## 实验内容与完成情况

### 案例1 贝壳网房源信息爬取（house 项目）

通过 `scrapy startproject house` 创建项目，在 `spiders/shell.py` 中编写爬虫（name="shell"），
在 `parse()` 中用 XPath 循环提取房源列表的楼盘名称、地址、均价，通过 `scrapy.Request` 递归
实现多页爬取；配置 CsvPipeline 将结果存入 `贝壳房源信息.csv`。
运行命令 `scrapy crawl shell`，成功抓取 10 页共 100 条房源数据。

教材 XPath 索引路径与分页参数已失效，改用 class 定位与真实分页 URL `/fangke/pgN`。

### 案例2 古诗文网唐诗三百首爬取（shici 项目）

通过 `scrapy startproject shici` 创建项目，在 `spiders/tangshi.py` 中编写两级爬虫：
列表页 `parse()` 提取诗词名称、作者及详情页链接，通过 `meta` 传递 Item，
详情页 `parse_detail()` 用 XPath 提取诗词正文。运行命令 `scrapy crawl tangshi`，
成功抓取唐诗数据并存入 `唐诗三百首.csv`。

教材入口 `/gushiwen/s` 返回 500 错误，改用真实入口 `/gushiwen/ts/`。

## 目录说明

- `house/`：案例1 Scrapy 项目（含爬虫代码、数据容器、Pipeline、配置、爬取结果 CSV）
- `shici/`：案例2 Scrapy 项目（含爬虫代码、数据容器、Pipeline、配置、爬取结果 CSV）
- `大数据采集与处理实验报告-5-姓名-学号-班级.docx`：完整实验报告
