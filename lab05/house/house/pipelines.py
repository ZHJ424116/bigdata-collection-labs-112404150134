# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

import csv

from itemadapter import ItemAdapter


class CsvPipeline:
    """通过 Pipeline 将采集到的房源数据保存到 CSV 文件。"""

    def open_spider(self, spider):
        # 爬虫启动时打开文件（utf-8-sig 让 Excel 打开中文不乱码）
        self.file = open("贝壳房源信息.csv", "w", newline="", encoding="utf-8-sig")
        self.writer = csv.writer(self.file)
        # 写入表头
        self.writer.writerow(["楼盘名称", "地址", "均价", "总价"])

    def close_spider(self, spider):
        # 爬虫结束时关闭文件
        self.file.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.writer.writerow([
            adapter.get("house", ""),
            adapter.get("address", ""),
            adapter.get("price", ""),
            adapter.get("total", ""),
        ])
        return item


class HousePipeline:
    def process_item(self, item, spider):
        return item
