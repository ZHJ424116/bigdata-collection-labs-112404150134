# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

import csv

from itemadapter import ItemAdapter


class CsvPipeline:
    """通过 Pipeline 将采集到的诗词数据保存到 CSV 文件。"""

    def open_spider(self, spider):
        # utf-8-sig 让 Excel 打开中文不乱码
        self.file = open("唐诗三百首.csv", "w", newline="", encoding="utf-8-sig")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["诗词名称", "作者", "诗词正文"])

    def close_spider(self, spider):
        self.file.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.writer.writerow([
            adapter.get("name", ""),
            adapter.get("author", ""),
            adapter.get("content", ""),
        ])
        return item


class ShiciPipeline:
    def process_item(self, item, spider):
        return item
