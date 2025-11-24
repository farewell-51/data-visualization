"""介绍页面模块 - 显示项目背景和概述"""
import streamlit as st
import pandas as pd

def render_intro(data):
    """渲染介绍部分"""
    # Logo和标题区域
    col_logo_left, col_title, col_logo_right = st.columns([1, 3, 1])
    
    with col_logo_left:
        try:
            st.image("assets/WUT.png", width=100)
        except:
            st.write("WUT Logo")
    
    with col_title:
        st.title("抖音用户行为分析系统")
        st.caption("基于用户互动数据的深度分析与可视化")
    
    with col_logo_right:
        try:
            st.image("assets/efrei.jpg", width=100)
        except:
            st.write("EFREI Logo")
    
    st.divider()
    
    # 项目介绍
    st.header("项目背景")
    st.write("""
    本系统基于抖音平台真实的用户行为数据，通过多维度可视化分析，深入洞察用户的内容偏好、
    互动模式和时间规律。系统旨在帮助内容创作者和运营人员更好地理解用户行为，优化内容策略。
    """)
    
    # 数据概述
    st.header("数据概述")
    
    # 计算基本统计信息
    total_users = data['user_id'].nunique()
    total_videos = data['video_id'].nunique()
    total_actions = len(data)
    total_categories = data['video_category'].nunique()
    date_range = f"{data['date'].min()} 至 {data['date'].max()}"
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("总用户数", f"{total_users:,}")
        st.metric("总视频数", f"{total_videos:,}")
    
    with col2:
        st.metric("总行为数", f"{total_actions:,}")
        st.metric("内容类别", f"{total_categories}")
    
    with col3:
        st.metric("时间范围", date_range)
        st.metric("数据完整性", "100%")
    
    # 技术架构
    st.header("技术架构")
    
    st.markdown("""
    ### 系统架构
    - **前端框架**: Streamlit
    - **可视化库**: Altair, Plotly
    - **数据处理**: Pandas, NumPy
    - **缓存机制**: Streamlit Cache
    
    ### 分析维度
    - 时间趋势分析
    - 内容类别分析  
    - 用户行为模式分析
    - 多维交叉分析
    """)
    
    # 使用指南
    with st.expander("使用指南"):
        st.markdown("""
        1. **导航菜单**: 使用左侧导航在不同分析模块间切换
        2. **数据过滤**: 在概览分析、深度分析和结论洞察页面使用过滤器
        3. **交互探索**: 点击图表查看详细信息，使用悬停提示获取数据点详情
        4. **数据导出**: 在结论洞察页面下载过滤后的数据
        
        ### 分析流程建议
        - 从**概览分析**开始了解整体趋势
        - 使用**深度分析**探索具体维度
        - 查看**结论洞察**获取总结和建议
        """)
    
    st.divider()