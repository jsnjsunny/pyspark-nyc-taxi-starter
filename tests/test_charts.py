from __future__ import annotations

import matplotlib.pyplot as plt

from tlc_practice.charts import bar, flow, hist, join_picture


def test_charts_build_without_showing():
    figure = bar(
        ["Card\n信用卡", "Cash\n现金"],
        [10, 4],
        title="Payments",
        title_zh="支付方式",
        xlabel="Type / 类型",
        ylabel="Trips / 行程数",
    )
    assert figure.axes
    plt.close(figure)

    figure = hist(
        [1.2, 1.4, 8.0, 40.0],
        title="Distance",
        title_zh="里程",
        xlabel="Miles / 英里",
        clip=(0, 20),
    )
    assert figure.axes
    plt.close(figure)

    figure = flow([("Read", "读入"), ("Chart", "画图")], title="Path", title_zh="路径")
    assert figure.axes
    plt.close(figure)

    figure = join_picture()
    assert figure.axes
    plt.close(figure)
