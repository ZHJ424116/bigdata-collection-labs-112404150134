# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ShellsItem(scrapy.Item):
    # 定义数据容器（对应教材 P180 图 7-23）
    house = scrapy.Field()    # 楼盘名称
    address = scrapy.Field()  # 楼盘地址
    price = scrapy.Field()    # 均价（元/㎡）
    total = scrapy.Field()    # 总价（教材字段，实际页面可能为空）
