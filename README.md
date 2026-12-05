# TLC Spark Practice / 纽约黄色出租车 Spark 入门练习

A small practice project for learning PySpark with public New York City yellow-taxi data. The lessons start from zero Spark vocabulary, use a 11,965-row sample, and draw a chart for each idea.

用纽约市公开的黄色出租车数据学习 PySpark 的小型练习项目。课程从零讲解 Spark 里的词，使用 11,965 行样本，并且每个想法都配一张图。

You need basic Python (variables and function calls). You do not need to have used Spark before.

你需要会一点 Python（变量和函数调用）。不需要事先用过 Spark。

```text
01 Read the table  →  02 Drop broken rows  →  03 Add zone names  →  04 Count and rank  →  05 One question
读入一张表            去掉坏行                 加上区域名称           计数和排名             回答一个问题
```

```mermaid
flowchart LR
  A["01 Read<br/>读入"] --> B["02 Clean<br/>清洗"]
  B --> C["03 Join<br/>连接"]
  C --> D["04 Group and windows<br/>汇总和窗口"]
  D --> E["05 One question<br/>一个完整问题"]
```

## What this is / 这是什么

Five short Jupyter lessons and a few Python helpers. They practice Spark DataFrames and Spark SQL on your own computer: read a file, look at it, filter rows, join a small lookup, aggregate, and use a window function. Each lesson has a goal, runnable code, charts, and a short note in English and Chinese.

五节短 Jupyter 课和几个 Python 小工具。它们在你自己的电脑上练习 Spark DataFrame 和 Spark SQL：读文件、查看、过滤、连接一张小对照表、汇总，以及使用窗口函数。每一课都有目标、可运行的代码、图表，以及中英对照的短说明。

## What this is not / 这不是什么

- It is not a production analytics system. The filters are practice choices.
- It is not an official TLC statistic. The charts describe one fixed subset.
- It is not affiliated with the City of New York, the TLC, or any employer.
- It does not contain workplace, bank, or private data.
- It is original practice material, not a copy of another tutorial repository.

- 这不是生产环境的分析系统。过滤规则是为了练习而做的选择。
- 这不是 TLC 的官方统计。图只描述一个固定子集。
- 本项目与纽约市、TLC、任何雇主都没有隶属关系。
- 这里没有工作数据、银行数据或私人数据。
- 这是原创练习材料，不是把别人的教程仓库换个名字。

## Words you will meet / 你会遇到的词

| English | 中文 | In one sentence |
| --- | --- | --- |
| DataFrame | 数据表 | A table with column names, held by Spark. |
| SparkSession | 会话 | The object that starts Spark. One per notebook. |
| schema | 表结构 | The column names and their types. |
| null | 空值 | Blank. It is not the number zero. |
| transformation | 转换 | A step Spark writes down and does not run yet, such as `filter`. |
| action | 动作 | A step that makes Spark actually compute, such as `count`, `show`, or collecting rows for a chart. |
| join | 连接 | Glue two tables together with a shared key. |
| aggregation | 汇总 | Collapse many rows into a few summary rows, such as a count or an average. |
| window function | 窗口函数 | Look at related rows, for example a rank inside each borough, without collapsing the whole group into one row. |
| local mode | 本地模式 | Spark runs on this computer. There is no cluster to connect to. |

## Prerequisites / 环境

- Python 3.10 or newer. These lessons were run with Python 3.12.
- A JDK, version 17 or 21. PySpark does not include Java. Check with `java -version`.
- pip.
- For Chinese text inside charts: a CJK font such as WenQuanYi Micro Hei or Noto Sans CJK. Without it, the English titles still draw, and the Chinese glyphs can come out as boxes.

- Python 3.10 或更新版本。这些课在 Python 3.12 上跑过。
- JDK 17 或 21。PySpark 不自带 Java。用 `java -version` 检查。
- pip。
- 图表里的中文需要一种中文字体，例如文泉驿微米黑或 Noto Sans CJK。没有字体时，英文标题仍能画出，中文可能变成方框。

On Debian or Ubuntu:

在 Debian 或 Ubuntu 上：

```bash
sudo apt-get update
sudo apt-get install -y openjdk-17-jre-headless fonts-wqy-zenhei
```

Checked here with PySpark 4.3.0 and OpenJDK 21. Spark 4 also works with Java 17.

本机验证时使用 PySpark 4.3.0 和 OpenJDK 21。Spark 4 也可以配合 Java 17。

## Setup / 安装

From the project folder / 在项目文件夹里：

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
export PYTHONPATH=src              # Windows: set PYTHONPATH=src
```

`requirements.txt` is enough for the smoke check (PySpark and Matplotlib). `requirements-dev.txt` adds pytest and Jupyter, which the lessons need.

只做冒烟检查时，`requirements.txt` 就够了（PySpark 和 Matplotlib）。`requirements-dev.txt` 额外包含 pytest 和 Jupyter，上课需要它们。

Or, with make / 或者用 make：

```bash
make setup
```

## Run the smoke check / 跑冒烟检查

This starts Spark, counts ten imaginary rows, then reads the real sample and the zone lookup.

这一步会启动 Spark，先数 10 行虚构数据，再读取真实样本和区域对照表。

```bash
export PYTHONPATH=src
python scripts/smoke_check.py
```

A good run ends with `Smoke check passed. / 冒烟检查通过。` The first start can take a bit, because Java has to wake up.

成功时最后一行是 `Smoke check passed. / 冒烟检查通过。` 第一次会稍慢，因为要启动 Java。

Tests, including that smoke check and the cleaning rules:

测试，包含这次冒烟检查和清洗规则：

```bash
python -m pytest
```

## Run the lessons / 上课

Run the notebooks from the project folder, top to bottom. Each notebook finds `src/` by itself.

在项目文件夹里从上到下运行笔记本。每个笔记本都会自己找到 `src/`。

```bash
export PYTHONPATH=src
python -m jupyter notebook
```

Open the files in `notebooks/` in this order:

按这个顺序打开 `notebooks/` 里的文件：

1. `01_read_and_inspect.ipynb` — open the sample, learn the columns, see payment type, hour, and distance.
2. `02_clean_trips.ipynb` — decide which rows are safe to average, and see what each rule removes.
3. `03_join_taxi_zones.ipynb` — attach borough and zone names.
4. `04_aggregations_and_windows.ipynb` — counts, averages, ranks, and hour-to-hour change.
5. `05_one_question.ipynb` — where and when are pickups busiest, and are those trips short?

1. `01_read_and_inspect.ipynb` — 打开样本，认识列，看支付方式、小时和里程。
2. `02_clean_trips.ipynb` — 决定哪些行适合拿来做平均，并看每条规则去掉了多少。
3. `03_join_taxi_zones.ipynb` — 加上区和区域的名字。
4. `04_aggregations_and_windows.ipynb` — 计数、平均值、排名，以及上一小时的变化。
5. `05_one_question.ipynb` — 什么地方、什么小时上车最多，那些行程短不短？

To execute every lesson in a terminal and save the charts back into the files:

在终端里跑完全部课程，并把图保存回笔记本文件：

```bash
export PYTHONPATH=src
python scripts/run_notebooks.py
```

There is no `%spark_sql`, `%%spark_code`, or other platform magic. The notebooks use ordinary PySpark.

这里没有 `%spark_sql`、`%%spark_code` 或其他平台魔法。笔记本用的是普通 PySpark。

## Data / 数据

The lessons use the committed sample. You can learn the whole set without downloading the 48 MB month file.

课程使用已经放进仓库的样本。不下载约 48 MB 的整月文件，也可以学完。

Details, hashes, and the license are in [docs/DATASETS.md](docs/DATASETS.md). Short version:

细节、校验值和许可见 [docs/DATASETS.md](docs/DATASETS.md)。简版：

- Publisher / 发布方: New York City Taxi and Limousine Commission.
- Page / 页面: <https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page>
- Terms linked by the AWS Open Data registry / AWS 开放数据注册表给出的条款: <https://www.nyc.gov/home/terms-of-use.page>
- The data is provided "AS IS". TLC says it did not create the trip records and does not vouch for their accuracy.
- The MIT license covers this repository's code and lessons only. It does not relicense the TLC files.

- 数据按“原样”提供。TLC 说明行程记录不是它自己产生的，也不保证准确。
- MIT 许可只覆盖本仓库的代码和课程，不会把 TLC 文件改成 MIT。

Optional full-file download / 可选的完整文件下载：

```bash
export PYTHONPATH=src
python scripts/download_data.py
```

Point a notebook at another parquet file with `TLC_TRIPS_PATH=/path/to/file.parquet`.

可以用 `TLC_TRIPS_PATH=/path/to/file.parquet` 让笔记本改读别的 parquet 文件。

## Docker / 用 Docker 跑

The image installs Java 17, a Chinese font, and the Python packages, then runs the smoke check. The first build downloads PySpark, so it is large.

镜像会安装 Java 17、中文字体和 Python 包，然后运行冒烟检查。第一次构建要下载 PySpark，体积不小。

```bash
docker build -t tlc-spark-practice .
docker run --rm tlc-spark-practice
```

To open the lessons from the container, bind-mount the project and start Jupyter yourself. Local Python is the path these lessons were executed with.

如果要在容器里上课，可以把项目目录挂载进去再启动 Jupyter。本仓库的课程是在本机 Python 里跑通的。

## Repository layout / 目录

```text
notebooks/          five lessons / 五节课
src/tlc_practice/   session, download, cleaning rules, charts / 会话、下载、清洗规则、画图
scripts/            smoke check, download, run all notebooks / 冒烟检查、下载、跑完全部笔记本
tests/              small checks / 小型测试
data/samples/       the subset and the zone lookup / 子集和区域表
data/cache/         full downloads, gitignored / 完整下载，不提交
docs/DATASETS.md    source, hash, license / 来源、校验值、许可
```

## Limits / 局限

- The sample is one fixed slice of January 2024 yellow taxis. It is not all of New York, and it is not a full month.
- Cash tips are not in the file. Do not read `tip_amount` as total tips.
- Yellow taxis and for-hire cars are different fleets. This file is yellow taxis only.
- A chart of this sample is a practice picture, not a policy result.
- Spark on a laptop uses a lot of memory for a full month. The sample is here so the lessons stay small. `local[2]` uses two threads on your machine.

- 样本是 2024 年 1 月黄色出租车的一个固定切片。它不是整个纽约，也不是完整的一个月。
- 现金小费不在文件里。不要把 `tip_amount` 当成全部小费。
- 黄色出租车和网约车不是同一支车队。这个文件只有黄色出租车。
- 基于这个样本的图是练习图，不是政策结论。
- 在笔记本上用 Spark 读整月数据会占不少内存。课程用小样本，就是为了保持轻便。`local[2]` 表示使用你这台电脑上的两个线程。

## If something fails / 如果失败了

| What you see | What to try |
| --- | --- |
| `java` is not found, or `JAVA_HOME` | Install JDK 17 or 21 and open a new terminal. |
| `No module named tlc_practice` | From the project folder, `export PYTHONPATH=src`, or run `make smoke`. |
| The first cell is slow and prints a hostname warning | Normal on a first start. Later cells reuse the same Spark session. |
| Chinese in a chart is a box | Install `fonts-wqy-zenhei` or Noto Sans CJK, then restart the notebook kernel. |
| A cell fails halfway down | Use the notebook menu to restart the kernel, then run from the top. |

| 你看到的现象 | 可以怎么做 |
| --- | --- |
| 找不到 `java`，或报 `JAVA_HOME` | 安装 JDK 17 或 21，然后新开一个终端。 |
| `No module named tlc_practice` | 在项目文件夹执行 `export PYTHONPATH=src`，或运行 `make smoke`。 |
| 第一个单元格很慢，并出现主机名警告 | 第一次启动时正常。后面的单元格会复用同一个 Spark 会话。 |
| 图里的中文是方框 | 安装 `fonts-wqy-zenhei` 或 Noto Sans CJK，然后重启笔记本内核。 |
| 跑到一半某个单元格失败 | 在笔记本菜单里重启内核，再从第一格开始跑。 |
