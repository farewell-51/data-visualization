
bash
streamlit run app.py
数据说明
数据来源：抖音用户行为数据

数据字段：user_id, video_id, video_category, like_type, relay_type, time

数据量：约23,000条记录

时间范围：2022年7月数据

项目结构
text
dy_action_analysis/
├── app.py                 # 主应用文件
├── requirements.txt       # 依赖包列表
├── sections/             # 页面模块
│   ├── intro.py          # 介绍页面
│   ├── overview.py       # 概览分析
│   ├── deep_dives.py     # 深入分析
│   └── conclusions.py    # 结论总结
├── utils/                # 工具模块
│   ├── io.py            # 数据加载
│   ├── prep.py          # 数据预处理
│   └── viz.py           # 可视化函数
├── data/                 # 数据文件
└── assets/              # 静态资源
作者
Yi Wu - 数据分析与可视化

许可证
本项目基于MIT许可证开源。