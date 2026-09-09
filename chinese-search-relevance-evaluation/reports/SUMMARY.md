# Chinese search relevance: evaluation report

Synthetic AI-assisted fixture authored 2026-09-09. Scores are against constructed rubric judgments, not independently collected human labels.

- Queries: 40; candidates: 120.
- Macro nDCG@1: 0.4500; macro nDCG@3: 0.7999.
- Top-ranked result has the best available label: 14/40 queries.
- Top-score lexical ties: 7; all-zero ideal groups: 0.

## Where the lexical baseline misses the best authored result

These are baseline-versus-rubric mismatches, not disagreements between human reviewers. Inspect candidate rationales in `rankings.csv` alongside query context in `data/fixture.json`.

| Query ID | Query | Top label | Best available label | nDCG@3 |
|---|---|---:|---:|---:|
| q002 | 青禾学院教务系统登录 | 2 | 3 | 0.7592 |
| q003 | 云杉笔记下载 | 1 | 3 | 0.7098 |
| q004 | 山岚博物馆预约入口 | 2 | 3 | 0.8340 |
| q005 | 星帆邮箱网页版 | 1 | 3 | 0.6310 |
| q006 | 松果商城订单查询 | 2 | 3 | 0.8340 |
| q007 | 澄明社区密码重置 | 1 | 3 | 0.7098 |
| q008 | 北辰书店营业时间 | 2 | 3 | 0.8428 |
| q009 | 白鹭云服务状态页 | 2 | 3 | 0.8428 |
| q010 | 新叶文档 API 文档 | 1 | 3 | 0.7098 |
| q013 | 室内绿萝叶子发黄原因 | 1 | 3 | 0.7098 |
| q015 | 怎样写会议纪要 | 1 | 3 | 0.7364 |
| q017 | 雨天拍照怎样保护相机 | 0 | 3 | 0.6653 |
| q020 | 拉链卡住布料怎么办 | 1 | 3 | 0.7098 |
| q021 | 上海周六双人陶艺课 300 元以内 | 1 | 3 | 0.6310 |
| q022 | 杭州宠物友好民宿 两晚 800 以内 | 1 | 3 | 0.5897 |
| q024 | 北京周日羽毛球场地 100 一小时 | 1 | 3 | 0.7482 |
| q025 | 深圳明天上午自行车租赁 | 0 | 3 | 0.5413 |
| q027 | 苏州本周亲子烘焙 6 岁 | 0 | 3 | 0.6309 |
| q032 | 小米 | 0 | 3 | 0.6309 |
| q033 | 鼠标 | 0 | 3 | 0.6443 |
| q034 | Java | 0 | 3 | 0.6443 |
| q035 | 蓝牙耳机连接不上 | 1 | 3 | 0.7098 |
| q036 | 附近的公园 | 1 | 3 | 0.7098 |
| q037 | 下周末展览 | 0 | 3 | 0.5413 |
| q038 | 便宜的咖啡机 | 1 | 3 | 0.7098 |
| q039 | 熊猫 | 0 | 3 | 0.6653 |
