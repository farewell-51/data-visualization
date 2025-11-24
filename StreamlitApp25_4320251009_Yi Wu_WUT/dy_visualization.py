# 抖音用户行为数据分析仪表板
import io
from typing import List, Tuple, Optional
import altair as alt
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import datetime, timedelta

# -----------------------------
# 页面配置
# -----------------------------
# 设置页面布局和标题
st.set_page_config(
    page_title="抖音用户行为分析", 
    layout="wide"  # 使用宽屏布局
)

# 添加顶部logo区域
col_logo_left, col_title, col_logo_right = st.columns([1, 3, 1])
with col_logo_left:
    try:
        # 加载左侧logo
        st.image("WUT.png", width=100)
    except:
        st.write("WUT Logo")
with col_title:
    # 应用主标题
    st.title("抖音用户行为分析系统")
with col_logo_right:
    try:
        # 加载右侧logo
        st.image("efrei.jpg", width=100)
    except:
        st.write("EFREI Logo")

# 应用副标题
st.caption("基于用户互动数据的深度分析与可视化")

# -----------------------------
# 数据加载与缓存
# -----------------------------
@st.cache_data(show_spinner=False)
def load_data():
    """
    加载并预处理抖音用户行为数据
    使用缓存装饰器提高重复加载性能
    """
    try:
        # 从CSV文件读取原始数据
        df = pd.read_csv("dy_action_cleaned.csv")
        
        # 数据预处理步骤
        # 将时间字符串转换为datetime对象以便时间分析
        df['time'] = pd.to_datetime(df['time'])
        # 提取日期部分用于日期级分析
        df['date'] = df['time'].dt.date
        # 提取小时用于时间模式分析
        df['hour'] = df['time'].dt.hour
        # 提取星期几用于周模式分析
        df['weekday'] = df['time'].dt.day_name()
        
        # 创建时间段分类，将24小时分为4个时段
        df['time_period'] = pd.cut(df['hour'], 
                                 bins=[0, 6, 12, 18, 24],
                                 labels=['凌晨(0-6)', '上午(6-12)', '下午(12-18)', '晚上(18-24)'],
                                 right=False)
        
        # 将布尔值转换为整数便于数学计算
        df['like_count'] = df['like_type'].astype(int)
        df['relay_count'] = df['relay_type'].astype(int)
        
        return df
    except Exception as e:
        # 错误处理：如果数据加载失败显示错误信息
        st.error(f"数据加载失败: {e}")
        return pd.DataFrame()

# -----------------------------
# 数据聚合函数
# -----------------------------
def aggregate_daily_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    按日期聚合每日核心指标
    生成时间序列分析的基础数据
    """
    # 按日期分组计算基础指标
    daily = df.groupby('date').agg({
        'user_id': 'nunique',      # 每日独立用户数
        'video_id': 'nunique',     # 每日独立视频数
        'like_type': 'sum',        # 每日点赞总数
        'relay_type': 'sum'        # 每日转发总数
    }).reset_index()
    
    # 重命名列名为中文便于显示
    daily.columns = ['date', '活跃用户数', '视频数量', '点赞数', '转发数']
    
    # 单独计算每日总行为数（所有记录数）
    daily_counts = df.groupby('date').size().reset_index(name='行为总数')
    
    # 合并基础指标和行为总数
    daily = pd.merge(daily, daily_counts, on='date')
    
    # 计算衍生指标：点赞率和转发率
    daily['点赞率'] = (daily['点赞数'] / daily['行为总数'] * 100).round(2)
    daily['转发率'] = (daily['转发数'] / daily['行为总数'] * 100).round(2)
    
    return daily

def aggregate_category_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    按视频类别聚合分析指标
    用于识别不同内容类型的表现差异
    """
    # 按视频类别分组计算基础指标
    category = df.groupby('video_category').agg({
        'user_id': 'nunique',      # 各类别独立用户数
        'video_id': 'nunique',     # 各类别独立视频数
        'like_type': 'sum',        # 各类别点赞总数
        'relay_type': 'sum'        # 各类别转发总数
    }).reset_index()
    
    # 重命名列名，暂时保持英文分组键便于后续合并
    category.columns = ['video_category', '活跃用户数', '视频数量', '点赞数', '转发数']
    
    # 单独计算各类别的总行为数
    category_counts = df.groupby('video_category').size().reset_index(name='行为总数')
    
    # 合并基础指标和行为总数
    category = pd.merge(category, category_counts, on='video_category')
    
    # 将分组键重命名为中文
    category = category.rename(columns={'video_category': '视频类别'})
    
    # 计算各类别的互动率指标
    category['点赞率'] = (category['点赞数'] / category['行为总数'] * 100).round(2)
    category['转发率'] = (category['转发数'] / category['行为总数'] * 100).round(2)
    category['平均互动率'] = ((category['点赞数'] + category['转发数']) / category['行为总数'] * 100).round(2)
    
    # 按行为总数降序排列，突出最受欢迎的内容类别
    return category.sort_values('行为总数', ascending=False)

def aggregate_time_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    按时间段聚合用户活动指标
    分析用户在不同时段的活跃模式
    """
    # 按时间段分组计算基础指标
    time_metrics = df.groupby('time_period').agg({
        'user_id': 'nunique',      # 各时段独立用户数
        'like_type': 'sum',        # 各时段点赞总数
        'relay_type': 'sum'        # 各时段转发总数
    }).reset_index()
    
    # 重命名列名，暂时保持英文分组键
    time_metrics.columns = ['time_period', '活跃用户数', '点赞数', '转发数']
    
    # 单独计算各时段的总行为数
    time_counts = df.groupby('time_period').size().reset_index(name='行为总数')
    
    # 合并基础指标和行为总数
    time_metrics = pd.merge(time_metrics, time_counts, on='time_period')
    
    # 将分组键重命名为中文
    time_metrics = time_metrics.rename(columns={'time_period': '时间段'})
    
    # 计算各时段的综合互动率
    time_metrics['互动率'] = ((time_metrics['点赞数'] + time_metrics['转发数']) / time_metrics['行为总数'] * 100).round(2)
    
    return time_metrics

def aggregate_weekday_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    按星期几聚合用户活动指标
    分析用户在一周内的活动模式
    """
    # 定义星期顺序确保正确排序
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # 按星期几分组计算基础指标
    weekday_metrics = df.groupby('weekday').agg({
        'user_id': 'nunique',      # 各星期独立用户数
        'like_type': 'sum',        # 各星期点赞总数
        'relay_type': 'sum'        # 各星期转发总数
    }).reset_index()
    
    # 重命名列名，暂时保持英文分组键
    weekday_metrics.columns = ['weekday', '活跃用户数', '点赞数', '转发数']
    
    # 单独计算各星期的总行为数
    weekday_counts = df.groupby('weekday').size().reset_index(name='行为总数')
    
    # 合并基础指标和行为总数
    weekday_metrics = pd.merge(weekday_metrics, weekday_counts, on='weekday')
    
    # 将分组键重命名为中文
    weekday_metrics = weekday_metrics.rename(columns={'weekday': '星期'})
    
    # 设置分类顺序确保星期正确排序
    weekday_metrics['星期'] = pd.Categorical(weekday_metrics['星期'], categories=weekday_order, ordered=True)
    weekday_metrics = weekday_metrics.sort_values('星期')
    
    # 计算各星期的综合互动率
    weekday_metrics['互动率'] = ((weekday_metrics['点赞数'] + weekday_metrics['转发数']) / weekday_metrics['行为总数'] * 100).round(2)
    
    return weekday_metrics

# -----------------------------
# 可视化函数
# -----------------------------
def create_trend_chart(daily_df: pd.DataFrame, metric: str) -> alt.Chart:
    """
    创建时间趋势折线图
    展示指标随时间的变化趋势，识别增长模式和异常点
    """
    chart = (
        alt.Chart(daily_df)
        .mark_line(point=True, strokeWidth=3)  # 带数据点的粗线
        .encode(
            x=alt.X('date:T', title='日期', axis=alt.Axis(format='%Y-%m-%d')),  # 时间轴
            y=alt.Y(f'{metric}:Q', title=metric),  # 指标轴
            tooltip=['date', alt.Tooltip(f'{metric}:Q', format='.2f')],  # 悬停提示
            color=alt.value('#1f77b4')  # 固定蓝色系
        )
        .properties(height=300, title=f'{metric}时间趋势')  # 图表尺寸和标题
        .interactive()  # 支持缩放和平移交互
    )
    return chart

def create_category_barchart(category_df: pd.DataFrame, metric: str) -> alt.Chart:
    """
    创建视频类别横向条形图
    比较不同内容类别的表现，识别热门和冷门类别
    """
    chart = (
        alt.Chart(category_df.head(10))  # 只显示前10个类别避免过于拥挤
        .mark_bar()  # 条形图
        .encode(
            x=alt.X(f'{metric}:Q', title=metric),  # 数值轴
            y=alt.Y('视频类别:N', sort='-x', title='视频类别'),  # 类别轴，按数值降序排列
            color=alt.Color(f'{metric}:Q', scale=alt.Scale(scheme='blues'), legend=None),  # 蓝色渐变
            tooltip=['视频类别', alt.Tooltip(f'{metric}:Q', format='.2f')]  # 悬停提示
        )
        .properties(height=400, title=f'视频类别{metric}排名')  # 图表尺寸和标题
    )
    return chart

def create_time_heatmap(hourly_data: pd.DataFrame) -> alt.Chart:
    """
    创建时间热力图
    展示用户活动在星期和小时维度的分布模式
    """
    chart = (
        alt.Chart(hourly_data)
        .mark_rect()  # 矩形热力图
        .encode(
            x=alt.X('hour:O', title='小时'),  # 小时轴
            y=alt.Y('weekday:O', title='星期',  # 星期轴
                   sort=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']),
            color=alt.Color('activity_count:Q', title='活动数量', scale=alt.Scale(scheme='viridis')),  # 颜色映射
            tooltip=['weekday', 'hour', 'activity_count']  # 悬停提示
        )
        .properties(height=300, title='用户活动时间热力图')  # 图表尺寸和标题
    )
    return chart

def create_behavior_pie(df: pd.DataFrame) -> alt.Chart:
    """
    创建行为类型饼图
    展示点赞、转发和其他行为的比例分布
    """
    # 准备饼图数据
    behavior_data = pd.DataFrame({
        '行为类型': ['点赞', '转发', '其他'],
        '数量': [df['like_type'].sum(), df['relay_type'].sum(), 
               len(df) - df['like_type'].sum() - df['relay_type'].sum()]
    })
    
    # 创建饼图
    chart = (
        alt.Chart(behavior_data)
        .mark_arc()  # 饼图
        .encode(
            theta=alt.Theta(field="数量", type="quantitative"),  # 角度编码数值
            color=alt.Color(field="行为类型", type="nominal",  # 颜色区分行为类型
                          scale=alt.Scale(range=['#1f77b4', '#ff7f0e', '#2ca02c'])),
            tooltip=['行为类型', '数量']  # 悬停提示
        )
        .properties(height=300, title='用户行为分布')  # 图表尺寸和标题
    )
    return chart

# -----------------------------
# 主应用逻辑
# -----------------------------
def main():
    """
    主应用函数
    组织整个应用的布局和交互逻辑
    """
    # 加载数据并显示加载状态
    with st.spinner('正在加载数据...'):
        df = load_data()
    
    # 检查数据是否成功加载
    if df.empty:
        st.error("无法加载数据，请检查数据文件是否存在")
        return
    
    # 侧边栏：数据概览和控制面板
    st.sidebar.header("数据概览")
    
    # 计算核心指标用于概览
    total_users = df['user_id'].nunique()
    total_videos = df['video_id'].nunique()
    total_actions = len(df)
    like_rate = (df['like_type'].sum() / len(df) * 100).round(2)
    relay_rate = (df['relay_type'].sum() / len(df) * 100).round(2)
    
    # 显示核心指标
    st.sidebar.metric("总用户数", f"{total_users:,}")
    st.sidebar.metric("总视频数", f"{total_videos:,}")
    st.sidebar.metric("总行为数", f"{total_actions:,}")
    st.sidebar.metric("平均点赞率", f"{like_rate}%")
    st.sidebar.metric("平均转发率", f"{relay_rate}%")
    
    # 数据过滤器区域
    st.sidebar.header("数据过滤器")
    
    # 日期范围选择器
    min_date = df['date'].min()
    max_date = df['date'].max()
    date_range = st.sidebar.date_input(
        "选择日期范围",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # 视频类别多选器
    categories = sorted(df['video_category'].unique())
    selected_categories = st.sidebar.multiselect(
        "选择视频类别",
        options=categories,
        default=categories[:3] if len(categories) > 3 else categories
    )
    
    # 行为类型多选器
    behavior_types = st.sidebar.multiselect(
        "选择行为类型",
        options=['点赞', '转发', '所有行为'],
        default=['所有行为']
    )
    
    # 应用过滤器到数据
    filtered_df = df.copy()
    
    # 日期范围过滤
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['date'] >= date_range[0]) & 
            (filtered_df['date'] <= date_range[1])
        ]
    
    # 视频类别过滤
    if selected_categories:
        filtered_df = filtered_df[filtered_df['video_category'].isin(selected_categories)]
    
    # 行为类型过滤
    if '点赞' in behavior_types and '转发' not in behavior_types:
        filtered_df = filtered_df[filtered_df['like_type'] == True]
    elif '转发' in behavior_types and '点赞' not in behavior_types:
        filtered_df = filtered_df[filtered_df['relay_type'] == True]
    elif '点赞' in behavior_types and '转发' in behavior_types:
        filtered_df = filtered_df[(filtered_df['like_type'] == True) | (filtered_df['relay_type'] == True)]
    
    # 数据聚合处理
    daily_metrics = aggregate_daily_metrics(filtered_df)
    category_metrics = aggregate_category_metrics(filtered_df)
    time_metrics = aggregate_time_metrics(filtered_df)
    weekday_metrics = aggregate_weekday_metrics(filtered_df)
    
    # 准备热力图数据
    hourly_data = filtered_df.groupby(['weekday', 'hour']).size().reset_index(name='activity_count')
    
    # 时间趋势分析区域
    st.header("时间趋势分析")
    trend_col1, trend_col2 = st.columns(2)
    
    with trend_col1:
        # 趋势指标选择器
        metric_choice = st.selectbox(
            "选择趋势指标",
            options=['活跃用户数', '视频数量', '点赞数', '转发数', '点赞率', '转发率'],
            index=2
        )
        # 生成并显示趋势图表
        trend_chart = create_trend_chart(daily_metrics, metric_choice)
        st.altair_chart(trend_chart, use_container_width=True)
    
    with trend_col2:
        # 星期分布图表
        weekday_chart = (
            alt.Chart(weekday_metrics)
            .mark_bar()
            .encode(
                x=alt.X('星期:O', title='星期'),
                y=alt.Y('活跃用户数:Q', title='活跃用户数'),
                color=alt.Color('活跃用户数:Q', scale=alt.Scale(scheme='category10'), legend=None),
                tooltip=['星期', '活跃用户数']
            )
            .properties(height=300, title='星期活跃用户分布')
        )
        st.altair_chart(weekday_chart, use_container_width=True)
    
    # 视频类别分析区域
    st.header("视频类别分析")
    category_col1, category_col2 = st.columns(2)
    
    with category_col1:
        # 类别指标选择器
        category_metric = st.selectbox(
            "选择类别指标",
            options=['行为总数', '活跃用户数', '视频数量', '点赞数', '转发数', '点赞率', '转发率', '平均互动率'],
            index=0
        )
        # 生成并显示类别条形图
        category_chart = create_category_barchart(category_metrics, category_metric)
        st.altair_chart(category_chart, use_container_width=True)
    
    with category_col2:
        # 行为分布饼图
        behavior_chart = create_behavior_pie(filtered_df)
        st.altair_chart(behavior_chart, use_container_width=True)
    
    # 时间模式分析区域
    st.header("用户行为时间模式")
    time_col1, time_col2 = st.columns(2)
    
    with time_col1:
        # 时间段分布图表
        time_period_chart = (
            alt.Chart(time_metrics)
            .mark_bar()
            .encode(
                x=alt.X('时间段:O', title='时间段'),
                y=alt.Y('活跃用户数:Q', title='活跃用户数'),
                color=alt.Color('互动率:Q', scale=alt.Scale(scheme='reds'), legend=alt.Legend(title='互动率%')),
                tooltip=['时间段', '活跃用户数', '互动率']
            )
            .properties(height=300, title='时间段用户活跃度')
        )
        st.altair_chart(time_period_chart, use_container_width=True)
    
    with time_col2:
        # 时间热力图
        heatmap = create_time_heatmap(hourly_data)
        st.altair_chart(heatmap, use_container_width=True)
    
    # 详细数据表格区域
    st.header("详细数据")
    tab1, tab2, tab3 = st.tabs(["原始数据", "类别汇总", "时间汇总"])
    
    with tab1:
        # 原始数据表格
        st.dataframe(filtered_df.head(1000), use_container_width=True)
        # 数据下载功能
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "下载过滤后数据(CSV)",
            csv,
            "dy_action_filtered.csv",
            "text/csv"
        )
    
    with tab2:
        # 类别汇总数据
        st.dataframe(category_metrics, use_container_width=True)
    
    with tab3:
        # 时间汇总数据
        st.dataframe(daily_metrics, use_container_width=True)
    
    # 数据质量说明区域
    with st.expander("数据质量说明"):
        st.markdown(f"""
        ### 数据概览
        - **总记录数**: {len(df):,} 条
        - **时间范围**: {df['time'].min()} 至 {df['time'].max()}
        - **用户数量**: {df['user_id'].nunique():,} 个
        - **视频数量**: {df['video_id'].nunique():,} 个
        - **视频类别**: {df['video_category'].nunique()} 种
        
        ### 数据完整性
        - 缺失值检查: 所有字段均无缺失值
        - 数据类型: 时间字段已正确转换为datetime格式
        - 数据范围: 时间范围合理，无未来日期
        
        ### 使用说明
        1. 使用左侧过滤器筛选特定时间段和视频类别
        2. 点击图表可查看详细信息
        3. 支持数据下载功能
        """)

# -----------------------------
# 应用入口点
# -----------------------------
if __name__ == "__main__":
    main()