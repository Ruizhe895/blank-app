import streamlit as st

st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
)
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import io

# 核心可视化函数，实现新的颜色逻辑和修复长度问题
def visualize_test_sequences(df):
    """
    处理数据并生成测试序列的可视化图表。
    - 以第一个测试为标准，高亮显示其他测试中与其步骤名称相同的步骤。
    """
    # 1. 数据清理和准备
    df.columns.values[0] = 'Step'
    test_columns = df.columns[1:]
    
    if len(test_columns) == 0:
        st.error("文件中未找到任何测试序列列。")
        return
        
    reference_test_name = test_columns[0] # 第一个测试作为标准
    
    # 填充 NaN 为空字符串，表示步骤缺失
    df = df.fillna('')
    
    # 移除所有测试序列中该行都为空的行
    df_filtered = df[df[test_columns].ne('').any(axis=1)].copy()
    
    if df_filtered.empty:
        st.warning("处理后的数据中没有找到任何有效的测试步骤。请检查您的文件格式。")
        return

    # 2. 颜色逻辑：基于第一个测试作为标准
    # a. 提取第一个测试中的所有独特步骤名称作为标准
    reference_procedures_data = df_filtered[df_filtered[reference_test_name] != '']
    reference_procedures = reference_procedures_data[reference_test_name].unique()
    
    # 定义 R-O-Y-G-B-I-V 颜色列表
    color_names = ['red', 'darkorange', 'gold', 'green', 'blue', 'indigo', 'darkviolet']
    
    # 为参考测试中的每个独特步骤分配颜色
    procedure_to_color = {}
    
    # 循环使用颜色列表
    for i, procedure in enumerate(reference_procedures):
        color = color_names[i % len(color_names)]
        procedure_to_color[procedure] = color
        
    # b. 将数据从宽格式转换为长格式
    df_long = pd.melt(df_filtered, id_vars=['Step'], var_name='Test Name', value_name='Procedure')
    
    # 过滤掉步骤为空的行 (即短序列末尾的空单元格)
    df_long = df_long[df_long['Procedure'] != '']
    
    # c. 应用新的颜色逻辑
    def get_color(procedure):
        if procedure in procedure_to_color:
            return procedure_to_color[procedure] # 与参考测试中的某一步骤名称匹配
        else:
            return 'lightgray' # 不在参考测试步骤集中

    df_long['Color'] = df_long['Procedure'].apply(get_color)

    # 3. 生成可视化图表
    test_names = df_long['Test Name'].unique()
    num_tests = len(test_names)
    
    # 调整图形大小
    fig, axes = plt.subplots(
        nrows=1, ncols=num_tests, figsize=(6 * num_tests, 10), sharey=True
    )

    if num_tests == 1:
        axes = [axes]
    
    # 绘制每个测试序列
    for i, test_name in enumerate(test_names):
        ax = axes[i]
        test_data = df_long[df_long['Test Name'] == test_name].copy()
        
        # 将步骤顺序转换为数字并排序
        try:
            test_data['Step Index'] = test_data['Step'].astype(int)
            test_data = test_data.sort_values(by='Step Index')
        except ValueError:
             st.error("步骤索引（文件中的第一列）必须是数字。请检查您的文件。")
             return
             
        # 绘制水平条形图
        bars = ax.barh(
            test_data['Step Index'],
            np.ones(len(test_data)),
            color=test_data['Color'],
            edgecolor='black',
            height=0.8
        )
        
        # 在条形图上添加步骤名称标签
        for bar, procedure in zip(bars, test_data['Procedure']):
            ax.text(
                bar.get_width() + 0.05,
                bar.get_y() + bar.get_height() / 2,
                procedure,
                va='center',
                ha='left',
                fontsize=12, # 增大字体大小
                fontweight='bold'
            )
            
        # 设置图表标题和标签
        ax.set_title(f'测试序列: {test_name}', fontsize=16)
        ax.set_xticks([])
        max_step = test_data['Step Index'].max() if not test_data.empty else 0
        ax.set_yticks(range(1, max_step + 1))
        ax.set_yticklabels(range(1, max_step + 1))
        ax.set_ylabel('步骤编号 (Step Number)', fontsize=14)
        ax.invert_yaxis()
        
    # 4. 图例 (Legend)
    
    # 生成图例所需的色块和标签
    matched_handles = [
        plt.Rectangle((0, 0), 1, 1, fc=color, ec="black")
        for color in procedure_to_color.values()
    ]
    matched_labels = [
        f'匹配: {procedure}' for procedure in procedure_to_color.keys()
    ]
    
    unique_handle = plt.Rectangle((0, 0), 1, 1, fc='lightgray', ec="black")
    unique_label = '不匹配/独特的步骤'
    
    legend_handles = matched_handles + [unique_handle]
    legend_labels = matched_labels + [unique_label]
    
    # 将图例放在图形的底部
    fig.legend(
        legend_handles,
        legend_labels,
        title=f"颜色标识 (基于 {reference_test_name} 的步骤名称)",
        loc='lower center',
        ncol=min(len(legend_labels), 4), # 调整列数以防止拥挤
        fontsize=10,
        title_fontsize=12,
        bbox_to_anchor=(0.5, 0)
    )

    fig.suptitle('测试序列对比可视化 (基于第一个测试的步骤名称高亮)', fontsize=18, fontweight='bold')
    plt.tight_layout(rect=[0, 0.05, 1, 0.9]) # 调整布局给图例留出空间
    
    # 在 Streamlit 中显示图表
    st.pyplot(fig)

# --- Streamlit UI 布局 ---
st.title('📊 测试序列对比与可视化')
st.markdown(f"""
请上传您的 **CSV** 或 **Excel (xlsx)** 文件。

**颜色说明 (以第一个测试为标准):**
* **彩色 (红/橙/黄/等)**: 该步骤的名称在您的**第一个测试序列**中出现过，每种颜色代表一种独特的步骤名称。
* **浅灰色**: 该步骤是其他测试所独有，其名称**未**在第一个测试序列中出现。

文件格式要求：
1. **第一行**：测试名称 (`test1`, `test2` 等)。
2. **第一列**：步骤编号 (1, 2, 3...)。
3. **每个测试名称下方**：按顺序排列的测试步骤名称。
---
""")

uploaded_file = st.file_uploader(
    "选择 CSV 或 Excel 文件:", 
    type=['csv', 'xlsx']
)

if uploaded_file is not None:
    # 根据文件类型读取数据
    try:
        if uploaded_file.name.endswith('.csv'):
            # 尝试使用逗号分隔，如果失败则尝试其他常见分隔符
            try:
                data = uploaded_file.getvalue().decode("utf-8")
                df = pd.read_csv(io.StringIO(data), sep=',')
            except:
                data = uploaded_file.getvalue().decode("utf-8")
                df = pd.read_csv(io.StringIO(data), sep='\t')
                
        elif uploaded_file.name.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file, header=0) 

        st.subheader("📁 已上传数据预览:")
        st.dataframe(df.head(10))

        # 调用可视化函数
        visualize_test_sequences(df)

    except Exception as e:
        st.error(f"文件处理出错: {e}")
        st.info("请确认文件格式正确，特别是第一行是标题，第一列是数字步骤。")