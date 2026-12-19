# -*- coding: utf-8 -*-

import re
import time
import urllib.request

import pymysql
from parsel import Selector

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "Zhj424116279",
    "database": "spider",
    "charset": "utf8mb4",
}


def get_db():
    """连接 MySQL 数据库，返回连接和游标。"""
    conn = pymysql.connect(**DB_CONFIG)
    return conn, conn.cursor()
def init_db():
    """创建 spider 数据库与 info 表，并插入一条测试数据。"""
    # 先不指定 database 连接，用于建库
    cfg = DB_CONFIG.copy()
    cfg.pop("database")
    conn = pymysql.connect(**cfg)
    cur = conn.cursor()
    cur.execute(
        "CREATE DATABASE IF NOT EXISTS spider "
        "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
    )
    conn.close()

    conn, cur = get_db()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            address VARCHAR(300),
            price VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
    )
    # 向表中新增一条数据（pymysql 参数化，防止 SQL 注入）
    cur.execute(
        "INSERT INTO info (name, address, price) VALUES (%s, %s, %s)",
        ("测试图书", "测试地址", "9.9"),
    )
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM info")
    print("【要求2】info 表记录数：", cur.fetchone()[0])
    conn.close()

def fetch(url, retries=6):
    """抓取网页 HTML，失败自动重试（目标站点偶发不稳定）。"""
    for i in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
                },
            )
            return urllib.request.urlopen(req, timeout=25).read().decode(
                "utf-8", "ignore"
            )
        except Exception as e:
            print(f"  第 {i + 1} 次请求失败：{type(e).__name__}，重试中...")
            time.sleep(1.5)
    return None


def clean(text):
    """去掉多余空白字符。"""
    return re.sub(r"\s+", "", text).strip() if text else ""

def crawl_douban():
    """爬取豆瓣新书速递，字段：书名、评分、出版信息、简介，存入 douban_book 表。"""
    url = "http://www.bspider.top/doubanbook/"
    html = fetch(url)
    if not html:
        print("【案例1】页面抓取失败")
        return

    conn, cur = get_db()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS douban_book (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            rating VARCHAR(20),
            pub_info TEXT,
            intro TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
    )

    sel = Selector(text=html)
    frames = sel.xpath('//div[@class="detail-frame"]')
    count = 0
    for f in frames:
        title = clean(f.xpath("./h2/a/text()").get())
        rating = clean(
            f.xpath(
                './p[@class="rating"]//span[contains(@class,"font-small")]/text()'
            ).get()
        )
        pub = clean(f.xpath('./p[@class="color-gray"]/text()').get())
        intro = clean(f.xpath('./p[@class="detail"]/text()').get())
        if not title:
            continue
        cur.execute(
            "INSERT INTO douban_book (title, rating, pub_info, intro) "
            "VALUES (%s, %s, %s, %s)",
            (title, rating, pub, intro),
        )
        count += 1

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM douban_book")
    total = cur.fetchone()[0]
    print(f"【案例1 豆瓣图书】本次插入 {count} 条，表中共 {total} 条")
    cur.execute("SELECT title, rating FROM douban_book LIMIT 3")
    for row in cur.fetchall():
        print("   ", row)
    conn.close()

def crawl_anjuke():
    """爬取安居客二手房，字段：标题、小区、地址、面积、总价、单价，存入 anjuke_house 表。"""
    url = "http://www.bspider.top/anjuke/"
    html = fetch(url)
    if not html:
        print("【案例2】页面抓取失败")
        return

    conn, cur = get_db()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS anjuke_house (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(300) NOT NULL,
            community VARCHAR(200),
            address VARCHAR(300),
            area VARCHAR(50),
            total_price VARCHAR(50),
            unit_price VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
    )

    sel = Selector(text=html)
    h3s = sel.xpath('//h3[@class="property-content-title-name"]')
    count = 0
    for h3 in h3s:
        box = h3.xpath("../../../..")
        title = clean(h3.xpath("@title").get() or h3.xpath("text()").get())
        comm = clean(
            box.xpath('.//p[@class="property-content-info-comm-name"]/text()').get()
        )
        addr = clean(
            "".join(
                box.xpath(
                    './/p[@class="property-content-info-comm-address"]//text()'
                ).getall()
            )
        )
        attrs = [
            clean(a)
            for a in box.xpath(
                './/div[@class="property-content-info"]/p[@class="property-content-info-text"]/text()'
            ).getall()
            if clean(a)
        ]
        area = attrs[0] if attrs else ""
        total_price = clean(
            box.xpath('.//span[@class="property-price-total-num"]/text()').get()
        )
        unit_price = clean(
            box.xpath('.//p[@class="property-price-average"]/text()').get()
        )
        if not title:
            continue
        cur.execute(
            "INSERT INTO anjuke_house "
            "(title, community, address, area, total_price, unit_price) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (title, comm, addr, area, total_price, unit_price),
        )
        count += 1

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM anjuke_house")
    total = cur.fetchone()[0]
    print(f"【案例2 安居客二手房】本次插入 {count} 条，表中共 {total} 条")
    cur.execute("SELECT title, community, total_price FROM anjuke_house LIMIT 3")
    for row in cur.fetchall():
        print("   ", row)
    conn.close()


if __name__ == "__main__":
    print("=" * 60)
    print("实验3 MySQL数据存储")
    print("=" * 60)
    init_db()          # 要求2：建库建表并新增数据
    crawl_douban()     # 案例1：豆瓣图书入库
    crawl_anjuke()     # 案例2：安居客二手房入库
    print("=" * 60)
    print("全部完成！")
