# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ShiciItem(scrapy.Item):
    # 定义数据容器（对应教材 P186 图 7-32）：诗词名称、作者、诗词正文
    name = scrapy.Field()     # 诗词名称
    author = scrapy.Field()   # 作者
    content = scrapy.Field()  # 诗词正文
