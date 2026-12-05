# Data sources / 数据来源

This project uses two public files from the New York City Taxi and Limousine Commission (TLC). The lessons run on a small subset so you do not have to download the full month first.

本项目只用纽约市出租车与豪华轿车委员会（TLC）的两个公开文件。课程跑在一个小子集上，所以一开始不必下载整月数据。

## What this is not / 这不是什么

These files are public city data. They are not workplace data, not a bank file, and not an official TLC report. This repository is not affiliated with the City of New York, the TLC, or any employer.

这些是城市公开数据，不是工作文件，不是银行数据，也不是 TLC 的正式报告。本仓库与纽约市、TLC、任何雇主都没有隶属关系。

## Files the lessons use / 课程直接使用的文件

| File | What it is | Rows |
| --- | --- | --- |
| `data/samples/yellow_tripdata_2024-01_sample.parquet` | A fixed subset of January 2024 yellow-taxi trips | 11,965 |
| `data/samples/taxi_zone_lookup.csv` | A verbatim copy of the TLC zone lookup | 265 zones |

| 文件 | 是什么 | 行数 |
| --- | --- | --- |
| `data/samples/yellow_tripdata_2024-01_sample.parquet` | 2024 年 1 月黄色出租车行程的固定子集 | 11,965 |
| `data/samples/taxi_zone_lookup.csv` | TLC 区域对照表的原样副本 | 265 个区域 |

The subset rule is also stored in `data/samples/SAMPLE_MANIFEST.json`.

子集规则也写在 `data/samples/SAMPLE_MANIFEST.json`。

## Publisher and download links / 发布方和下载链接

Yellow and green taxi pages, dictionaries, and the file links:

黄色出租车页面、数据字典和文件链接：

- Trip record page: <https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page>
- Yellow-trip data dictionary (PDF, dated March 18, 2025 on the copy fetched for this project): <https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf>
- January 2024 yellow trips (about 48 MB, 2,964,624 rows): <https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet>
- Taxi zone lookup (about 12 KB): <https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv>

Those two file URLs are the links published on the TLC page. In the page HTML the trip-file href contains a trailing space. The URL above does not. It is the same file.

上面两个文件地址就是 TLC 页面上公布的链接。页面 HTML 里，行程文件的链接末尾多了一个空格。上面写下的地址没有这个空格，指向的是同一个文件。

SHA-256 recorded on 2026-12-05:

2026-12-05 记录的 SHA-256：

- `yellow_tripdata_2024-01.parquet`: `c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510` (49,961,641 bytes)
- `taxi_zone_lookup.csv`: `1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed` (12,331 bytes)

The download script checks these hashes. If TLC replaces a file, the script stops instead of silently accepting the new bytes.

下载脚本会核对这两个校验值。如果 TLC 更换了文件，脚本会停下来，不会悄悄接受新文件。

```bash
python scripts/download_data.py
python scripts/download_data.py --write-sample
```

The first command fills `data/cache/` (gitignored). The second rebuilds the committed sample. Rebuilding can change the parquet bytes even when the rows stay the same, because Spark writes new file metadata. The sample committed here was written with PySpark 4.3.0.

第一条命令把文件放进 `data/cache/`（已被 git 忽略）。第二条会重建提交在仓库里的样本。即使行没有变，parquet 字节也可能变，因为 Spark 会写入新的文件元数据。这里提交的样本是用 PySpark 4.3.0 写的。

## How the 11,965 rows were chosen / 这 11,965 行是怎么选的

Keep a row when `pmod(xxhash64(string casts of the columns below), 247) = 0`.

当下面这些列先转成字符串、再做 `xxhash64`、再对 247 取余，余数为 0 时，留下这一行。

Columns / 列：`tpep_pickup_datetime`, `tpep_dropoff_datetime`, `PULocationID`, `DOLocationID`, `fare_amount`, `trip_distance`, `total_amount`, `VendorID`.

This is a fixed subset for practice. It is not a sample designed for official statistics. About 1 row in 247 is kept. Do not publish these charts as TLC statistics.

这是为了练习而固定下来的子集，不是为官方统计设计的抽样。大约每 247 行留下 1 行。不要把这些图当成 TLC 的统计结果对外发布。

On 2026-12-05 the full January file's pickup timestamps ran from `2002-12-31 22:59:39` through `2024-02-01 00:01:15`. The 11,965-row subset happened to fall entirely inside January 2024. The date filter in the lessons still matters when you point the code at the full file.

2026-12-05 看到的完整 1 月文件，上车时间从 `2002-12-31 22:59:39` 一直到 `2024-02-01 00:01:15`。这 11,965 行碰巧都落在 2024 年 1 月。当你改用完整文件时，课程里的日期规则仍然有用。

## Column names worth knowing / 值得先知道的列名

The dictionary describes `airport_fee`. This January 2024 file spells the column `Airport_fee`. The 2025 congestion column `cbd_congestion_fee` is not in this file. Lesson 1 shows the schema that Spark actually reads.

字典里写的是 `airport_fee`。这份 2024 年 1 月文件里的列名是 `Airport_fee`。2025 年才出现的 `cbd_congestion_fee` 不在这个文件里。第 1 课会展示 Spark 真正读到的表结构。

Zone IDs 264 and 265 are in the lookup as Unknown and Outside of NYC. Newark Airport is ID 1, and its borough value is `EWR`.

区域编号 264 和 265 在对照表里是 Unknown（未知）和 Outside of NYC（纽约市外）。纽瓦克机场是 1 号，Borough 列的值是 `EWR`。

## License and accuracy / 许可和准确性

The TLC page says the trip records were collected by technology providers and given to the TLC. It also says:

TLC 页面说明，行程记录由技术厂商采集后提供给 TLC，并写明：

> The trip data was not created by the TLC, and TLC makes no representations as to the accuracy of these data.

Chinese translation by this project, not an official TLC translation: 这些行程数据不是 TLC 自己产生的，TLC 也不对这些数据的准确性作出陈述。

The AWS Open Data registry entry for this dataset lists the license as the NYC.gov Terms of Use:

这份数据在 AWS 开放数据注册表中的许可指向纽约市网站使用条款：

- <https://registry.opendata.aws/nyc-tlc-trip-records-pds/>
- <https://www.nyc.gov/home/terms-of-use.page>

Those terms are website terms. They are not an open-source software license, and this project does not relabel the data as MIT, CC0, or public domain. The terms provide NYC.gov materials "AS IS" and "AS AVAILABLE", without warranty.

这些是网站使用条款，不是开源软件许可证。本项目不会把数据改标成 MIT、CC0 或公有领域。条款对 NYC.gov 上的材料按“原样”和“现有状态”提供，不作保证。

The MIT license in `LICENSE` covers the original code, notebooks, and docs only. See `NOTICE`.

`LICENSE` 里的 MIT 许可只覆盖原创的代码、笔记本和文档。见 `NOTICE`。

Please attribute the data to the City of New York, Taxi and Limousine Commission, TLC Trip Record Data.

使用数据时请注明来源：纽约市出租车与豪华轿车委员会（TLC）行程记录数据。
