### Hive同步Doris失败

- 大概率是doris分区不存在问题（内置动态分区功能）
- 查询报错信息步骤：
    1. 先查Hive表是否有数据，数据是否正常
    2. 在日志里看错误信息（Syn2doirs_dm_network_optimization_kpi_stat_d_1786345481146355212）
    3. 在Doris里执行`show load where label='Syn2doirs_dm_network_optimization_kpi_stat_d_1786345481146355212'`命令，查看报错url地址，访问该地址，查看详细错误信息
    4. 显示Reason: no partition for this tuple即为分区不存在，需要新建分区
- 新建分区代码：
    ```sql
    ALTER TABLE dm_network_optimization_kpi_stat_d SET ("dynamic_partition.enable" = "false");  -- 关闭动态分区
    ALTER TABLE dm_network_optimization_kpi_stat_d ADD PARTITION P_20260525 VALUES [('2026-05-25'), ('2026-05-26'));  -- 新建分区（设置分区间隔）
    ALTER TABLE dm_network_optimization_kpi_stat_d SET ("dynamic_partition.enable" = "true");  -- 开启动态分区
    ```   

查看分区：
- Hive: show partitions xxx
- Doris: show partitions from xxx
- GP：在开发环境里搜索gp_partition


