import re

import scrapy

from house.items import ShellsItem  # 导入自定义的数据容器


class ShellSpider(scrapy.Spider):
    # 爬虫名称：启动时用 scrapy crawl shell，必须与 name 一致
    name = "shell"

    # 允许的域名（只写域名，不要带路径）
    allowed_domains = ["www.bspider.top"]

    # 起始 URL：贝壳网重庆新房列表页（首页即第 1 页）
    start_urls = ["http://www.bspider.top/fangke/"]

    # 控制最多爬取多少页（站点共 100 页，教学演示默认先爬 10 页）
    MAX_PAGE = 10

    def parse(self, response):
        """核心解析函数：提取本页所有房源，再翻页继续抓取。"""

        # 定位每一条房源：教材 XPath 为 //ul[@class="resblock-list-wrapper"]/li
        for row in response.xpath('//ul[@class="resblock-list-wrapper"]/li'):
            # 初始化数据容器必须放在循环内部，否则所有数据会互相覆盖
            item = ShellsItem()

            # 楼盘名称：教材用 ./div/div[1]/a/text()，此处改用 class 定位更稳定
            item["house"] = row.xpath(
                './/div[@class="resblock-name"]/a/text()'
            ).get(default="").strip()

            # 楼盘地址：normalize-space 去掉换行和制表符等空白字符
            item["address"] = row.xpath(
                'normalize-space(.//a[@class="resblock-location"])'
            ).get(default="").strip()

            # 均价：取价格数字 + 单位描述（如 "10000" + "元/㎡(均价)"）
            number = row.xpath(
                './/div[contains(@class, "main-price")]//span[@class="number"]/text()'
            ).get(default="").strip()
            desc = row.xpath(
                './/div[contains(@class, "main-price")]//span[@class="desc"]/text()'
            ).get(default="").strip()
            item["price"] = (number + desc).strip()

            # 若价格是"价格待定"等文字，上面拼接为空，则回退取整段文字
            if not item["price"]:
                item["price"] = row.xpath(
                    'normalize-space(.//div[contains(@class, "main-price")])'
                ).get(default="").strip()

            # 总价：教材用 ./div/div[4]/div[2]/text()，当前页面无独立总价字段则留空
            item["total"] = row.xpath(
                'normalize-space(.//div[contains(@class, "total-price")])'
            ).get(default="").strip()

            yield item

        # ---------- 多页爬取 ----------
        # 真实分页 URL 为路径形式 /fangke/pgN（教材写的 ?pg= 参数已失效）
        # 从当前 URL 解析页码，构造下一页请求，递归调用 parse
        match = re.search(r"/pg(\d+)", response.url)
        current_page = int(match.group(1)) if match else 1

        if current_page < self.MAX_PAGE:
            next_page = current_page + 1
            next_url = "http://www.bspider.top/fangke/pg%d" % next_page
            yield scrapy.Request(next_url, callback=self.parse)
