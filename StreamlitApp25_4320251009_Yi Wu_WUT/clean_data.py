import pandas as pd

# 读取数据
df = pd.read_csv("dy_action.csv")

# 查看前几行
print(df.head())

# 查看数据基本信息
print(df.info())

# 查看统计摘要
print(df.describe(include='all'))

# 检查每列缺失值数量
print(df.isnull().sum())

# 如果缺失值很少，可以直接删除
df = df.dropna()

# 或者用特定值填充，例如用众数填充分类变量
df['video_category'] = df['video_category'].fillna(df['video_category'].mode()[0])

# 检查重复行
print(f"重复行数: {df.duplicated().sum()}")

# 删除重复行
df = df.drop_duplicates()

# 转换日期列为 datetime 类型
df['time'] = pd.to_datetime(df['time'], format='%Y/%m/%d %H:%M')

# 转换 like_type, relay_type 为布尔型或类别型
df['like_type'] = df['like_type'].astype(bool)
df['relay_type'] = df['relay_type'].astype(bool)

# 转换 video_category 为类别型
df['video_category'] = df['video_category'].astype('category')

# 检查数值型列的异常值（如 user_id, video_id）
print(df[['user_id', 'video_id']].describe())

# 可根据业务逻辑设定合理范围，例如 user_id 应大于 0
df = df[df['user_id'] > 0]
df = df[df['video_id'] > 0]

# 查看分类变量的唯一值
print(df['video_category'].value_counts())

# 如果有拼写不一致的情况，可以进行统一
df['video_category'] = df['video_category'].str.strip().str.lower()

# 保存为新的 CSV 文件
df.to_csv("dy_action_cleaned.csv", index=False)

