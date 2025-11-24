"""可视化模块 - 图表创建和样式管理"""
import altair as alt
import pandas as pd

def create_trend_chart(daily_df, metric):
    """创建时间趋势图表"""
    if daily_df.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=300)
    
    # 计算数据的范围，用于设置合适的纵轴范围
    data_min = daily_df[metric].min()
    data_max = daily_df[metric].max()
    data_range = data_max - data_min
    
    # 设置纵轴范围，留出一些边距
    if data_range > 0:
        # 对于有变化的数据，设置纵轴范围为数据最小值的90%到最大值的110%
        domain_min = max(0, data_min - data_range * 0.1)  # 确保最小值不为负
        domain_max = data_max + data_range * 0.1
    else:
        # 对于没有变化的数据，设置一个合理的范围
        domain_min = max(0, data_min * 0.9) if data_min > 0 else 0
        domain_max = data_max * 1.1 if data_max > 0 else 1
    
    chart = (
        alt.Chart(daily_df)
        .mark_line(point=True, strokeWidth=3)
        .encode(
            x=alt.X('date:T', title='日期', axis=alt.Axis(format='%Y-%m-%d')),
            y=alt.Y(
                f'{metric}:Q', 
                title=metric,
                # 设置纵轴范围，不强制从0开始
                scale=alt.Scale(domain=[domain_min, domain_max], nice=False)
            ),
            tooltip=['date', alt.Tooltip(f'{metric}:Q', format='.2f')],
            color=alt.value('#1f77b4')
        )
        .properties(height=300, title=f'{metric}时间趋势')
        .interactive()
    )
    return chart

def create_weekday_chart(weekday_metrics):
    """创建星期分布图表"""
    if weekday_metrics.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=300)
    
    chart = (
        alt.Chart(weekday_metrics)
        .mark_bar()
        .encode(
            x=alt.X('星期:O', title='星期', sort=['Monday', 'Tuesday', 'Wednesday', 
                                                'Thursday', 'Friday', 'Saturday', 'Sunday']),
            y=alt.Y('活跃用户数:Q', title='活跃用户数'),
            color=alt.Color('活跃用户数:Q', scale=alt.Scale(scheme='blues'), legend=None),
            tooltip=['星期', '活跃用户数', '互动率']
        )
        .properties(height=300, title='星期活跃用户分布')
    )
    return chart

def create_category_barchart(category_df, metric):
    """创建视频类别条形图"""
    if category_df.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=400)
    
    # 限制显示数量避免过于拥挤
    display_data = category_df.head(10)
    
    chart = (
        alt.Chart(display_data)
        .mark_bar()
        .encode(
            x=alt.X(
                f'{metric}:Q', 
                title=metric,
                # 设置zero=False，不强制从0开始
                scale=alt.Scale(zero=False)
            ),
            y=alt.Y('视频类别:N', sort='-x', title='视频类别'),
            color=alt.Color(f'{metric}:Q', scale=alt.Scale(scheme='blues'), legend=None),
            tooltip=['视频类别', alt.Tooltip(f'{metric}:Q', format='.2f')]
        )
        .properties(height=400, title=f'视频类别{metric}排名')
    )
    return chart

def create_behavior_pie(df):
    """创建行为类型饼图"""
    if df.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=300)
    
    behavior_data = pd.DataFrame({
        '行为类型': ['点赞', '转发', '其他'],
        '数量': [df['like_type'].sum(), df['relay_type'].sum(), 
               len(df) - df['like_type'].sum() - df['relay_type'].sum()]
    })
    
    chart = (
        alt.Chart(behavior_data)
        .mark_arc()
        .encode(
            theta=alt.Theta(field="数量", type="quantitative"),
            color=alt.Color(field="行为类型", type="nominal", 
                          scale=alt.Scale(range=['#1f77b4', '#ff7f0e', '#2ca02c'])),
            tooltip=['行为类型', '数量']
        )
        .properties(height=300, title='用户行为分布')
    )
    return chart

def create_time_heatmap(hourly_data):
    """创建时间热力图"""
    if hourly_data.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=300)
    
    chart = (
        alt.Chart(hourly_data)
        .mark_rect()
        .encode(
            x=alt.X('hour:O', title='小时'),
            y=alt.Y('weekday:O', title='星期', 
                   sort=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']),
            color=alt.Color('activity_count:Q', title='活动数量', scale=alt.Scale(scheme='viridis')),
            tooltip=['weekday', 'hour', 'activity_count']
        )
        .properties(
            height=300, 
            title='用户活动时间热力图'
        )
    )
    return chart

def create_time_period_chart(time_metrics):
    """创建时间段分布图表"""
    if time_metrics.empty:
        return alt.Chart(pd.DataFrame()).mark_text(text="无数据").properties(height=300)
    
    chart = (
        alt.Chart(time_metrics)
        .mark_bar()
        .encode(
            x=alt.X('时间段:O', title='时间段'),
            y=alt.Y('活跃用户数:Q', title='活跃用户数'),
            color=alt.Color('互动率:Q', scale=alt.Scale(scheme='reds'), legend=alt.Legend(title='互动率%')),
            tooltip=['时间段', '活跃用户数', '互动率']
        )
        .properties(
            height=300, 
            title='时间段用户活跃度'
        )
    )
    return chart