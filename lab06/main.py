# -*- coding: utf-8 -*-

import pandas as pd

# CSV 文件路径（与 main.py 同目录的上一级）
CSV_PATH = r"D:\爬虫\实验六\药品销售数据.csv"

def require1():
    print("=" * 50)
    print("【要求1】读取数据、去除空值、打印第一笔记录")
    print("=" * 50)

    # read_csv() 读取 CSV 文件；utf-8-sig 解决中文编码问题
    data = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    print("原始数据行数：", len(data))          # 6536 条（含空值）

    # dropna() 去除包含空值的记录
    data = data.dropna()
    print("去空值后行数：", len(data))          # 6533 条

    # iloc[] 按位置访问第一行数据
    print("第一笔记录：")
    print(data.iloc[0])

    return data


def require2(data):
    print("\n" + "=" * 50)
    print("【要求2】实收金额的统计指标")
    print("=" * 50)

    # 通过列名索引访问“实收金额”这一列
    money = data["实收金额"]

    # 调用 pandas 内置统计函数
    print("最大值：", money.max())
    print("最小值：", money.min())
    print("均值：", round(money.mean(), 2))
    print("和：", round(money.sum(), 2))
    print("方差：", round(money.var(), 2))


def require3(data):
    print("\n" + "=" * 50)
    print("【要求3】添加“单价”和“折扣”两列")
    print("=" * 50)

    data = data.copy()  # 复制一份，避免修改原数据

    # apply() + lambda 代替循环，逐行计算
    # 单价 = 应收金额 / 销售数量
    data["单价"] = data.apply(
        lambda x: x["应收金额"] / x["销售数量"], axis=1
    )
    # 折扣 = 实收金额 / 应收金额
    data["折扣"] = data.apply(
        lambda x: x["实收金额"] / x["应收金额"], axis=1
    )

    # 展示新增两列后的前几行（保留两位小数便于查看）
    print(data[["商品名称", "应收金额", "销售数量", "实收金额", "单价", "折扣"]]
          .head().round(2).to_string())

    return data


def require4(data):
    print("\n" + "=" * 50)
    print("【要求4】各商品总销量（按降序排序）")
    print("=" * 50)

    # groupby() 按“商品名称”分组，对“销售数量”求和，sort_values() 降序排列
    result = data.groupby("商品名称")["销售数量"].sum().sort_values(ascending=False)
    print(result.to_string())


if __name__ == "__main__":
    data = require1()      # 读取 + 去空 + 打印第一笔
    require2(data)         # 统计实收金额
    data = require3(data)  # 添加单价、折扣两列
    require4(data)         # 分组统计总销量
