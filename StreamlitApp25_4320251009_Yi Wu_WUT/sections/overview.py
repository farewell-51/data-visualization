"""概览分析模块 - 显示数据概览和趋势分析"""
import streamlit as st
import pandas as pd
from utils.viz import create_trend_chart, create_weekday_chart

def render_overview(filtered_data, aggregated_data):
    """渲染概览分析部分"""
    # 页面标题
    st.header("数据概览与趋势分析")
    st.write("本部分展示用户行为的整体趋势和基本模式")
    
    # 关键指标概览
    st.subheader("关键指标概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_users = filtered_data['user_id'].nunique()
        st.metric("活跃用户数", f"{current_users:,}")
    
    with col2:
        current_actions = len(filtered_data)
        st.metric("行为总数", f"{current_actions:,}")
    
    with col3:
        current_like_rate = (filtered_data['like_type'].sum() / len(filtered_data) * 100).round(2)
        st.metric("点赞率", f"{current_like_rate}%")
    
    with col4:
        current_relay_rate = (filtered_data['relay_type'].sum() / len(filtered_data) * 100).round(2)
        st.metric("转发率", f"{current_relay_rate}%")
    
    # 时间趋势分析
    st.subheader("时间趋势分析")
    
    # 指标选择
    metric_choice = st.selectbox(
        "选择趋势指标",
        options=['活跃用户数', '视频数量', '点赞数', '转发数', '点赞率', '转发率'],
        index=2,
        key="trend_metric"
    )
    
    # 趋势图表
    trend_chart = create_trend_chart(aggregated_data['daily_metrics'], metric_choice)
    st.altair_chart(trend_chart, use_container_width=True)
    
    # 星期分布分析
    st.subheader("星期活跃模式")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 星期分布图表
        weekday_chart = create_weekday_chart(aggregated_data['weekday_metrics'])
        st.altair_chart(weekday_chart, use_container_width=True)
    
    with col2:
        # 星期统计数据
        st.dataframe(
            aggregated_data['weekday_metrics'][['星期', '活跃用户数', '互动率']],
            use_container_width=True,
            hide_index=True
        )
    
    st.divider()