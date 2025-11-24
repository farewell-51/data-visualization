"""数据输入输出模块 - 数据加载和缓存管理"""
import pandas as pd
import streamlit as st
from .prep import preprocess_data, validate_data

@st.cache_data(show_spinner=False)
def load_data():
    """
    加载抖音用户行为数据
    使用缓存机制提升重复加载性能
    """
    try:
        # 从CSV文件读取数据
        df = pd.read_csv("data/dy_action_cleaned.csv")
        
        # 基本数据验证
        if df.empty:
            st.error("数据文件为空")
            return pd.DataFrame()
            
        # 数据验证
        validation_issues = validate_data(df)
        if validation_issues:
            st.error("数据验证发现问题:")
            for issue in validation_issues:
                st.error(f"- {issue}")
            return pd.DataFrame()
            
        # 数据预处理
        df_processed = preprocess_data(df)
        
        # 检查预处理是否成功
        if 'date' not in df_processed.columns:
            st.error("数据预处理失败，无法创建日期字段")
            return pd.DataFrame()
            
        return df_processed
        
    except FileNotFoundError:
        st.error("数据文件未找到，请确保 data/dy_action_cleaned.csv 存在")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"数据加载失败: {str(e)}")
        return pd.DataFrame()