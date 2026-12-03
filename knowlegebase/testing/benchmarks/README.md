# 数据库压测证据

[返回测试与性能](../README.md)

本目录保存 2026-10-01 的采样文件与汇总。复跑工具位于 [backend/basic-agent/tools/dbbench/](../../../backend/basic-agent/tools/dbbench/)，新一轮结果由这些工具写入各自的 `results/` 目录。

JSON 文件记录各库的测试数据，`.du` 与 `.mem` 分别记录磁盘和内存采样，`backup.txt` 记录备份测量。

## Linux

- [linux-duckdb-crash-batch.json](results-2026-10-01/linux-duckdb-crash-batch.json)
- [linux-duckdb-crash-single.json](results-2026-10-01/linux-duckdb-crash-single.json)
- [linux-duckdb.du](results-2026-10-01/linux-duckdb.du)
- [linux-duckdb.json](results-2026-10-01/linux-duckdb.json)
- [linux-mongo.du](results-2026-10-01/linux-mongo.du)
- [linux-mongo.json](results-2026-10-01/linux-mongo.json)
- [linux-mongo.mem](results-2026-10-01/linux-mongo.mem)
- [linux-mysql.du](results-2026-10-01/linux-mysql.du)
- [linux-mysql.json](results-2026-10-01/linux-mysql.json)
- [linux-mysql.mem](results-2026-10-01/linux-mysql.mem)
- [linux-postgres.du](results-2026-10-01/linux-postgres.du)
- [linux-postgres.json](results-2026-10-01/linux-postgres.json)
- [linux-postgres.mem](results-2026-10-01/linux-postgres.mem)
- [linux-sqlite-crash-batch.json](results-2026-10-01/linux-sqlite-crash-batch.json)
- [linux-sqlite-crash-single.json](results-2026-10-01/linux-sqlite-crash-single.json)
- [linux-sqlite-locked-mixed.json](results-2026-10-01/linux-sqlite-locked-mixed.json)
- [linux-sqlite-locked.json](results-2026-10-01/linux-sqlite-locked.json)
- [linux-sqlite-tuned-crash-batch.json](results-2026-10-01/linux-sqlite-tuned-crash-batch.json)
- [linux-sqlite-tuned-crash-single.json](results-2026-10-01/linux-sqlite-tuned-crash-single.json)
- [linux-sqlite-tuned-mixed.json](results-2026-10-01/linux-sqlite-tuned-mixed.json)
- [linux-sqlite-tuned.du](results-2026-10-01/linux-sqlite-tuned.du)
- [linux-sqlite-tuned.json](results-2026-10-01/linux-sqlite-tuned.json)
- [linux-sqlite.du](results-2026-10-01/linux-sqlite.du)
- [linux-sqlite.json](results-2026-10-01/linux-sqlite.json)
- [linux-surreal.du](results-2026-10-01/linux-surreal.du)
- [linux-surreal.json](results-2026-10-01/linux-surreal.json)
- [linux-surreal.mem](results-2026-10-01/linux-surreal.mem)

## macOS

- [mac-duckdb-crash-batch.json](results-2026-10-01/mac-duckdb-crash-batch.json)
- [mac-duckdb-crash-single.json](results-2026-10-01/mac-duckdb-crash-single.json)
- [mac-duckdb.du](results-2026-10-01/mac-duckdb.du)
- [mac-duckdb.json](results-2026-10-01/mac-duckdb.json)
- [mac-mongo-crash-batch.json](results-2026-10-01/mac-mongo-crash-batch.json)
- [mac-mongo-crash-single.json](results-2026-10-01/mac-mongo-crash-single.json)
- [mac-mongo-default-crash-1.json](results-2026-10-01/mac-mongo-default-crash-1.json)
- [mac-mongo-default-crash-2.json](results-2026-10-01/mac-mongo-default-crash-2.json)
- [mac-mongo-default-crash-3.json](results-2026-10-01/mac-mongo-default-crash-3.json)
- [mac-mongo-journal-crash-1.json](results-2026-10-01/mac-mongo-journal-crash-1.json)
- [mac-mongo-journal-crash-2.json](results-2026-10-01/mac-mongo-journal-crash-2.json)
- [mac-mongo-journal-crash-3.json](results-2026-10-01/mac-mongo-journal-crash-3.json)
- [mac-mongo.du](results-2026-10-01/mac-mongo.du)
- [mac-mongo.json](results-2026-10-01/mac-mongo.json)
- [mac-mongo.mem](results-2026-10-01/mac-mongo.mem)
- [mac-mysql-crash-batch.json](results-2026-10-01/mac-mysql-crash-batch.json)
- [mac-mysql-crash-single.json](results-2026-10-01/mac-mysql-crash-single.json)
- [mac-mysql.du](results-2026-10-01/mac-mysql.du)
- [mac-mysql.json](results-2026-10-01/mac-mysql.json)
- [mac-mysql.mem](results-2026-10-01/mac-mysql.mem)
- [mac-postgres-crash-batch.json](results-2026-10-01/mac-postgres-crash-batch.json)
- [mac-postgres-crash-single.json](results-2026-10-01/mac-postgres-crash-single.json)
- [mac-postgres.du](results-2026-10-01/mac-postgres.du)
- [mac-postgres.json](results-2026-10-01/mac-postgres.json)
- [mac-postgres.mem](results-2026-10-01/mac-postgres.mem)
- [mac-sqlite-crash-batch.json](results-2026-10-01/mac-sqlite-crash-batch.json)
- [mac-sqlite-crash-single.json](results-2026-10-01/mac-sqlite-crash-single.json)
- [mac-sqlite-locked-mixed.json](results-2026-10-01/mac-sqlite-locked-mixed.json)
- [mac-sqlite-locked.json](results-2026-10-01/mac-sqlite-locked.json)
- [mac-sqlite-tuned-crash-batch.json](results-2026-10-01/mac-sqlite-tuned-crash-batch.json)
- [mac-sqlite-tuned-crash-single.json](results-2026-10-01/mac-sqlite-tuned-crash-single.json)
- [mac-sqlite-tuned-mixed.json](results-2026-10-01/mac-sqlite-tuned-mixed.json)
- [mac-sqlite-tuned.du](results-2026-10-01/mac-sqlite-tuned.du)
- [mac-sqlite-tuned.json](results-2026-10-01/mac-sqlite-tuned.json)
- [mac-sqlite.du](results-2026-10-01/mac-sqlite.du)
- [mac-sqlite.json](results-2026-10-01/mac-sqlite.json)
- [mac-surreal-crash-batch.json](results-2026-10-01/mac-surreal-crash-batch.json)
- [mac-surreal-crash-single.json](results-2026-10-01/mac-surreal-crash-single.json)
- [mac-surreal.du](results-2026-10-01/mac-surreal.du)
- [mac-surreal.json](results-2026-10-01/mac-surreal.json)
- [mac-surreal.mem](results-2026-10-01/mac-surreal.mem)

## 备份

- [backup.txt](results-2026-10-01/backup.txt)

## 汇总

- [Linux 汇总](results-2026-10-01/summary-linux.md)
- [macOS 汇总](results-2026-10-01/summary-mac.md)
