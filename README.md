# Live Viewer Monitor

Simple Python工具，用于轮询直播接口并将实时观看人数和累计观看人数记录到CSV。

## 功能
- 定期调用提供 `viewer_count` （实时观看人数）和可选 `cumulative_viewers`（累计观看人数）的HTTP接口。
- 如果接口未提供累计值，脚本会根据监测期间出现的最大实时人数进行近似。
- 将监测结果保存为CSV（包含时间戳、实时观看人数、累计观看人数）。

## 使用方法
1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 运行监测脚本：
   ```bash
   python monitor.py <接口地址> --duration 120 --interval 5 --output viewer_metrics.csv
   ```
   参数说明：
   - `<接口地址>`：返回JSON的HTTP接口，需包含 `viewer_count` 字段，可选 `cumulative_viewers` 字段。
   - `--duration`：监测时长（秒），默认60。
   - `--interval`：轮询间隔（秒），默认5。
   - `--timeout`：HTTP请求超时时间（秒），默认5。
   - `--output`：CSV输出路径，默认 `viewer_metrics.csv`。

运行结束后，可在CSV文件中查看每次轮询的时间戳、实时观看人数和累计观看人数。
