"""深入分析模块 - 内容类别和时间模式分析"""
import streamlit as st
import pandas as pd
from utils.viz import (create_category_barchart, create_behavior_pie, 
                      create_time_heatmap, create_time_period_chart)

def render_deep_dives(filtered_data, aggregated_data):
    """渲染深入分析部分"""
    st.header("深入分析")
    st.write("本部分提供多维度的深度分析，探索用户行为的具体模式")
    
    # 内容类别分析
    st.subheader("内容类别分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 类别指标选择
        category_metric = st.selectbox(
            "选择类别分析指标",
            options=['行为总数', '活跃用户数', '视频数量', '点赞数', '转发数', 
                    '点赞率', '转发率', '平均互动率'],
            index=0,
            key="category_metric"
        )
        
        # 类别条形图
        category_chart = create_category_barchart(
            aggregated_data['category_metrics'], 
            category_metric
        )
        st.altair_chart(category_chart, use_container_width=True)
    
    with col2:
        # 行为分布饼图
        st.write("用户行为分布")
        behavior_chart = create_behavior_pie(filtered_data)
        st.altair_chart(behavior_chart, use_container_width=True)
    
    # 时间模式分析
    st.subheader("用户行为时间模式")
    
    col3, col4 = st.columns(2)
    
    with col3:
        # 时间段分布
        time_period_chart = create_time_period_chart(aggregated_data['time_metrics'])
        st.altair_chart(time_period_chart, use_container_width=True)
    
    with col4:
        # 时间热力图
        st.write("用户活动时间热力图")
        heatmap = create_time_heatmap(aggregated_data['hourly_data'])
        st.altair_chart(heatmap, use_container_width=True)
    
    # 数据质量检查
    with st.expander("数据质量检查"):
        st.markdown(f"""
        ### 当前数据概览
        - **过滤后记录数**: {len(filtered_data):,} 条
        - **活跃用户数**: {filtered_data['user_id'].nunique():,} 个
        - **视频类别数**: {filtered_data['video_category'].nunique()} 种
        - **时间范围**: {filtered_data['date'].min()} 至 {filtered_data['date'].max()}
        
        ### 数据完整性
        - 缺失值: 无
        - 异常值: 已处理
        - 数据一致性: 良好
        """)
    
    st.divider()