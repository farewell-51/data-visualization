"""
抖音用户行为分析系统 - 主应用文件
作者: Yi Wu
"""
import streamlit as st

# 导入自定义模块
from utils.io import load_data
from utils.prep import prepare_filtered_data
from sections.intro import render_intro
from sections.overview import render_overview
from sections.deep_dives import render_deep_dives
from sections.conclusions import render_conclusions

def main():
    """主应用函数"""
    # 页面配置
    st.set_page_config(
        page_title="抖音用户行为分析系统",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 初始化session state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "介绍"
    
    # 侧边栏 - 导航菜单
    with st.sidebar:
        # 作者信息
        st.header("项目信息")
        st.write("**作者:** Yi Wu")
        st.write("**项目:** 抖音用户行为分析")
        st.divider()
        
        # 导航菜单
        st.header("导航菜单")
        page_options = ["介绍", "概览分析", "深度分析", "结论总结"]
        current_page = st.radio(
            "选择分析模块",
            options=page_options,
            index=page_options.index(st.session_state.current_page)
        )
        
        # 更新当前页面状态
        st.session_state.current_page = current_page
        
        st.divider()
        
        # 数据过滤器（在需要过滤的页面显示）
        if current_page in ["概览分析", "深度分析", "结论总结"]:
            st.header("数据过滤器")
            
            # 加载数据用于过滤器
            data = load_data()
            if not data.empty:
                # 检查是否成功创建了date列
                if 'date' in data.columns:
                    # 日期范围选择
                    min_date = data['date'].min()
                    max_date = data['date'].max()
                    date_range = st.date_input(
                        "选择日期范围",
                        value=(min_date, max_date),
                        min_value=min_date,
                        max_value=max_date
                    )
                    
                    # 视频类别选择
                    categories = sorted(data['video_category'].unique())
                    selected_categories = st.multiselect(
                        "选择视频类别",
                        options=categories,
                        default=categories[:3] if len(categories) > 3 else categories
                    )
                    
                    # 行为类型选择
                    behavior_types = st.multiselect(
                        "选择行为类型",
                        options=['点赞', '转发', '所有行为'],
                        default=['所有行为']
                    )
                    
                    # 存储过滤器状态
                    st.session_state.date_range = date_range
                    st.session_state.selected_categories = selected_categories
                    st.session_state.behavior_types = behavior_types
                else:
                    st.warning("数据预处理未完成，无法使用日期过滤器")
    
    # 主内容区域 - 根据导航显示不同页面
    current_page = st.session_state.current_page
    
    # 加载数据（所有页面都需要）
    data = load_data()
    if data.empty:
        st.error("数据加载失败，请检查数据文件")
        return
    
    # 检查数据预处理是否成功
    if 'date' not in data.columns:
        st.error("数据预处理失败，请检查数据格式")
        return
    
    # 应用过滤器并准备数据（过滤页面需要）
    if current_page in ["概览分析", "深度分析", "结论总结"]:
        filtered_data, aggregated_data = prepare_filtered_data(data)
    else:
        # 介绍页面不需要过滤数据
        filtered_data, aggregated_data = data, {}
    
    # 渲染对应页面
    if current_page == "介绍":
        render_intro(data)
    elif current_page == "概览分析":
        render_overview(filtered_data, aggregated_data)
    elif current_page == "深度分析":
        render_deep_dives(filtered_data, aggregated_data)
    elif current_page == "结论总结":
        render_conclusions(filtered_data, aggregated_data)

if __name__ == "__main__":
    main()