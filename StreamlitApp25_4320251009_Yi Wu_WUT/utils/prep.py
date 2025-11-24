"""数据预处理模块 - 数据清洗、特征工程和聚合计算"""
import pandas as pd
import numpy as np
import streamlit as st

def validate_data(df):
    """验证数据完整性"""
    issues = []
    
    # 检查必要列
    required_columns = ['user_id', 'video_id', 'video_category', 'like_type', 'relay_type', 'time']
    for col in required_columns:
        if col not in df.columns:
            issues.append(f"缺少必要列: {col}")
    
    # 检查时间列格式
    if 'time' in df.columns:
        try:
            pd.to_datetime(df['time'])
        except:
            issues.append("时间列格式不正确")
    
    # 检查布尔列
    if 'like_type' in df.columns:
        if not df['like_type'].isin([True, False]).all():
            issues.append("like_type列包含非布尔值")
    
    if 'relay_type' in df.columns:
        if not df['relay_type'].isin([True, False]).all():
            issues.append("relay_type列包含非布尔值")
    
    return issues

def preprocess_data(df):
    """数据预处理和特征工程"""
    df_processed = df.copy()
    
    # 确保时间列存在且格式正确
    if 'time' not in df_processed.columns:
        st.error("数据中缺少'time'列")
        return df_processed
    
    try:
        # 时间字段处理
        df_processed['time'] = pd.to_datetime(df_processed['time'])
        df_processed['date'] = df_processed['time'].dt.date
        df_processed['hour'] = df_processed['time'].dt.hour
        df_processed['weekday'] = df_processed['time'].dt.day_name()
        
        # 时间段分类
        df_processed['time_period'] = pd.cut(
            df_processed['hour'], 
            bins=[0, 6, 12, 18, 24],
            labels=['凌晨(0-6)', '上午(6-12)', '下午(12-18)', '晚上(18-24)'],
            right=False
        )
        
        # 数值转换
        df_processed['like_count'] = df_processed['like_type'].astype(int)
        df_processed['relay_count'] = df_processed['relay_type'].astype(int)
        
    except Exception as e:
        st.error(f"数据预处理失败: {e}")
    
    return df_processed

def prepare_filtered_data(df):
    """
    准备过滤后的数据和各种聚合数据
    使用session state中的过滤器设置
    """
    # 数据预处理
    df_processed = preprocess_data(df)
    
    # 应用过滤器
    filtered_df = apply_filters(df_processed)
    
    # 计算各种聚合数据
    aggregated_data = calculate_aggregations(filtered_df)
    
    return filtered_df, aggregated_data

def apply_filters(df):
    """应用用户选择的过滤器"""
    filtered_df = df.copy()
    
    # 从session state获取过滤器值
    date_range = st.session_state.get('date_range', None)
    selected_categories = st.session_state.get('selected_categories', [])
    behavior_types = st.session_state.get('behavior_types', ['所有行为'])
    
    # 日期范围过滤（只有在date列存在时才应用）
    if 'date' in filtered_df.columns and date_range and len(date_range) == 2:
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
    
    return filtered_df

def calculate_aggregations(df):
    """计算各种数据聚合"""
    aggregations = {}
    
    # 每日指标聚合
    aggregations['daily_metrics'] = aggregate_daily_metrics(df)
    
    # 类别指标聚合
    aggregations['category_metrics'] = aggregate_category_metrics(df)
    
    # 时间段指标聚合
    aggregations['time_metrics'] = aggregate_time_metrics(df)
    
    # 星期指标聚合
    aggregations['weekday_metrics'] = aggregate_weekday_metrics(df)
    
    # 小时热力图数据
    aggregations['hourly_data'] = df.groupby(['weekday', 'hour']).size().reset_index(name='activity_count')
    
    return aggregations

def aggregate_daily_metrics(df):
    """按日期聚合指标"""
    if df.empty or 'date' not in df.columns:
        return pd.DataFrame()
        
    daily = df.groupby('date').agg({
        'user_id': 'nunique',
        'video_id': 'nunique', 
        'like_type': 'sum',
        'relay_type': 'sum'
    }).reset_index()
    
    daily.columns = ['date', '活跃用户数', '视频数量', '点赞数', '转发数']
    
    # 计算行为总数
    daily_counts = df.groupby('date').size().reset_index(name='行为总数')
    daily = pd.merge(daily, daily_counts, on='date')
    
    # 计算比率指标
    daily['点赞率'] = (daily['点赞数'] / daily['行为总数'] * 100).round(2)
    daily['转发率'] = (daily['转发数'] / daily['行为总数'] * 100).round(2)
    
    return daily

def aggregate_category_metrics(df):
    """按视频类别聚合指标"""
    if df.empty:
        return pd.DataFrame()
        
    category = df.groupby('video_category').agg({
        'user_id': 'nunique',
        'video_id': 'nunique',
        'like_type': 'sum',
        'relay_type': 'sum'
    }).reset_index()
    
    category.columns = ['video_category', '活跃用户数', '视频数量', '点赞数', '转发数']
    
    # 计算行为总数
    category_counts = df.groupby('video_category').size().reset_index(name='行为总数')
    category = pd.merge(category, category_counts, on='video_category')
    
    # 重命名和计算比率
    category = category.rename(columns={'video_category': '视频类别'})
    category['点赞率'] = (category['点赞数'] / category['行为总数'] * 100).round(2)
    category['转发率'] = (category['转发数'] / category['行为总数'] * 100).round(2)
    category['平均互动率'] = ((category['点赞数'] + category['转发数']) / category['行为总数'] * 100).round(2)
    
    return category.sort_values('行为总数', ascending=False)

def aggregate_time_metrics(df):
    """按时间段聚合指标"""
    if df.empty:
        return pd.DataFrame()
        
    time_metrics = df.groupby('time_period').agg({
        'user_id': 'nunique',
        'like_type': 'sum',
        'relay_type': 'sum'
    }).reset_index()
    
    time_metrics.columns = ['time_period', '活跃用户数', '点赞数', '转发数']
    
    # 计算行为总数
    time_counts = df.groupby('time_period').size().reset_index(name='行为总数')
    time_metrics = pd.merge(time_metrics, time_counts, on='time_period')
    
    # 重命名和计算比率
    time_metrics = time_metrics.rename(columns={'time_period': '时间段'})
    time_metrics['互动率'] = ((time_metrics['点赞数'] + time_metrics['转发数']) / time_metrics['行为总数'] * 100).round(2)
    
    return time_metrics

def aggregate_weekday_metrics(df):
    """按星期聚合指标"""
    if df.empty:
        return pd.DataFrame()
        
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    weekday_metrics = df.groupby('weekday').agg({
        'user_id': 'nunique',
        'like_type': 'sum',
        'relay_type': 'sum'
    }).reset_index()
    
    weekday_metrics.columns = ['weekday', '活跃用户数', '点赞数', '转发数']
    
    # 计算行为总数
    weekday_counts = df.groupby('weekday').size().reset_index(name='行为总数')
    weekday_metrics = pd.merge(weekday_metrics, weekday_counts, on='weekday')
    
    # 重命名和设置顺序
    weekday_metrics = weekday_metrics.rename(columns={'weekday': '星期'})
    weekday_metrics['星期'] = pd.Categorical(weekday_metrics['星期'], categories=weekday_order, ordered=True)
    weekday_metrics = weekday_metrics.sort_values('星期')
    
    # 计算比率
    weekday_metrics['互动率'] = ((weekday_metrics['点赞数'] + weekday_metrics['转发数']) / weekday_metrics['行为总数'] * 100).round(2)
    
    return weekday_metrics