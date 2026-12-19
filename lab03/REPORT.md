# 大数据采集与处理实验3 —— MySQL 数据存储（pymysql）

- 姓名：张海俊
- 学号：112404150134
- 班级：软件1241

## 实验内容与完成情况

使用 MySQL + pymysql 完成数据存储实验，包括软件安装、建库建表和两个爬虫案例入库：

### 环境安装
- 安装 MySQL 8.0.46（监听 3306 端口）及 MySQL Workbench 图形化管理工具
- pip 安装 pymysql 2.2.8，导入测试通过

### 建库建表
创建 `spider` 数据库与 `info` 表（utf8mb4 字符集），用 pymysql 连接后向 `info` 表新增 1 条测试数据，`SELECT` 验证成功。

### 案例1 豆瓣图书爬取入库
用 urllib 请求 + parsel XPath 解析 `//div[@class="detail-frame"]`，提取书名、评分、出版信息、简介，通过 pymysql 插入 `douban_book` 表，成功入库 **40 条**。

### 案例2 安居客二手房爬取入库
解析 `//h3[@class="property-content-title-name"]`，提取标题、小区、地址、面积、总价、单价，插入 `anjuke_house` 表，成功入库 **60 条**。

数据库最终验证：`info` 表 1 条、`douban_book` 表 40 条、`anjuke_house` 表 60 条。以上均已实跑验证通过。

## 目录说明

- `main.py`：完整实验代码（数据库连接、建表、豆瓣图书入库、安居客二手房入库）
- `大数据采集与处理实验报告-3-姓名-学号-班级.docx`：完整实验报告（含完成情况、问题、问答题与代码）
- `1.png`、`2.png`：main.py 代码截图
- `pymysql.png`：Workbench 中 spider 数据库截图
- `安装.png`：MySQL Workbench 安装截图

## 说明

数据库密码写在 `main.py` 的 `DB_CONFIG` 中，代码在本机 MySQL 环境下可直接运行。
