import re

import scrapy

from shici.items import ShiciItem  # 导入数据容器


class TangshiSpider(scrapy.Spider):
    # 爬虫名称：启动时用 scrapy crawl tangshi
    name = "tangshi"

    # 约束域名范围
    allowed_domains = ["www.bspider.top"]

    # 起始 URL：唐诗三百首列表页（教材写的 /gushiwen/s 已失效，真实入口是 /gushiwen/ts/）
    # 所有诗词都列在这一页，不需要分页
    start_urls = ["http://www.bspider.top/gushiwen/ts/"]

    def parse(self, response):
        """列表页解析：提取诗词名称、作者和详情页链接，再发二级请求。"""
        # 列表页 XPath：//div[@class="typecont"]/span（教材 P186）
        for row in response.xpath('//div[@class="typecont"]/span'):
            item = ShiciItem()

            # 诗词名称：a 标签的文本
            item["name"] = row.xpath("./a/text()").get(default="").strip()

            # 作者：span 标签中的文本，形如 "(王之涣)"，去掉括号
            author = row.xpath("text()").get(default="").strip()
            item["author"] = author.strip("()")

            # 详情页链接：a 标签的 href，构造成完整 URL
            href = row.xpath("./a/@href").get(default="")
            detail_url = response.urljoin(href)

            # 发送详情页请求，用 meta 把已解析的 item 传递给 parse_detail
            yield scrapy.Request(
                detail_url,
                meta={"item": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        """详情页解析：提取诗词正文，接收 parse 传来的 item 后一起 yield。"""
        item = response.meta["item"]

        # 正文 XPath：//div[@class="contson"]，用 string() 取整段文本
        content = response.xpath('string(//div[@class="contson"])').get(default="")

        # 数据清洗：去掉首尾空白、换行和多余空格
        content = re.sub(r"\s+", "", content).strip()
        item["content"] = content

        yield item
