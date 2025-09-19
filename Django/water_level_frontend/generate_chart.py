import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import numpy as np

# 创建public目录（如果不存在）
public_dir = 'public'
if not os.path.exists(public_dir):
    os.makedirs(public_dir)

# 解析数据
data = []
lines = """datetime,predicted_water_level
2025/9/16 1:00,4.648818
2025/9/16 2:00,4.6845264
2025/9/16 3:00,4.7319264
2025/9/16 4:00,4.7874155
2025/9/16 5:00,4.819776
2025/9/16 6:00,4.8399806
2025/9/16 7:00,4.8612185
2025/9/16 8:00,4.8698854
2025/9/16 9:00,4.8862705
2025/9/16 10:00,4.8927393
2025/9/16 11:00,4.8854117
2025/9/16 12:00,4.876681
2025/9/16 13:00,4.855819
2025/9/16 14:00,4.846082
2025/9/16 15:00,4.8459153
2025/9/16 16:00,4.8370476
2025/9/16 17:00,4.8267655
2025/9/16 18:00,4.8258367
2025/9/16 19:00,4.8145065
2025/9/16 20:00,4.8094983
2025/9/16 21:00,4.8206825
2025/9/16 22:00,4.812165
2025/9/16 23:00,4.814604
2025/9/17 0:00,4.915035
2025/9/17 1:00,5.056289
2025/9/17 2:00,5.1617217
2025/9/17 3:00,5.2069693
2025/9/17 4:00,5.248406
2025/9/17 5:00,5.2736177
2025/9/17 6:00,5.255574
2025/9/17 7:00,5.1974306
2025/9/17 8:00,5.161643
2025/9/17 9:00,5.1687922
2025/9/17 10:00,5.227133
2025/9/17 11:00,5.3761473
2025/9/17 12:00,5.542969
2025/9/17 13:00,5.6464915
2025/9/17 14:00,5.679575
2025/9/17 15:00,5.644053
2025/9/17 16:00,5.5783706
2025/9/17 17:00,5.574423
2025/9/17 18:00,5.6592016
2025/9/17 19:00,5.748213
2025/9/17 20:00,5.797961
2025/9/17 21:00,5.800636
2025/9/17 22:00,5.7543864
2025/9/17 23:00,5.6544714
2025/9/18 0:00,5.5459905""".split('\n')

for line in lines[1:]:  # 跳过标题行
    parts = line.split(',')
    if len(parts) == 2:
        data.append({
            'datetime': parts[0].strip(),
            'predicted_water_level': float(parts[1].strip())
        })

df = pd.DataFrame(data)
df['datetime'] = pd.to_datetime(df['datetime'], format='%Y/%m/%d %H:%M')

# 创建科技感水位预测图表
fig = make_subplots(
    rows=2, cols=1,
    row_heights=[0.7, 0.3],
    specs=[[{"type": "scatter"}], [{"type": "bar"}]],
    subplot_titles=("钱塘江水位预测趋势", "水位变化率"),
    vertical_spacing=0.12
)

# 添加主要水位预测线
fig.add_trace(
    go.Scatter(
        x=df['datetime'],
        y=df['predicted_water_level'],
        mode='lines',
        name='预测水位',
        line=dict(color='#00B4D8', width=3),
        fill='tozeroy',
        fillcolor='rgba(0, 180, 216, 0.2)'
    ),
    row=1, col=1
)

# 添加警戒水位线
fig.add_trace(
    go.Scatter(
        x=[df['datetime'].min(), df['datetime'].max()],
        y=[5.5, 5.5],
        mode='lines',
        name='警戒水位 (5.5米)',
        line=dict(color='#FF5252', width=2, dash='dash')
    ),
    row=1, col=1
)

# 添加注意水位线
fig.add_trace(
    go.Scatter(
        x=[df['datetime'].min(), df['datetime'].max()],
        y=[5.0, 5.0],
        mode='lines',
        name='注意水位 (5.0米)',
        line=dict(color='#FFB74D', width=2, dash='dash')
    ),
    row=1, col=1
)

# 计算水位变化率
df['water_level_change'] = df['predicted_water_level'].diff().fillna(0)

# 添加水位变化率柱状图
fig.add_trace(
    go.Bar(
        x=df['datetime'],
        y=df['water_level_change'],
        name='水位变化率',
        marker_color=np.where(df['water_level_change'] >= 0, '#4CAF50', '#F44336')
    ),
    row=2, col=1
)

# 添加当前水位标记
current_level = df['predicted_water_level'].iloc[23]  # 2025/9/17 0:00的水位
fig.add_trace(
    go.Scatter(
        x=[df['datetime'].iloc[23]],
        y=[current_level],
        mode='markers+text',
        name='当前水位',
        marker=dict(color='#03045E', size=12, symbol='diamond'),
        text=[f"{current_level:.2f}米"],
        textposition="top center",
        textfont=dict(color='#03045E')
    ),
    row=1, col=1
)

# 添加最高水位标记
max_level_idx = df['predicted_water_level'].idxmax()
max_level = df['predicted_water_level'].iloc[max_level_idx]
fig.add_trace(
    go.Scatter(
        x=[df['datetime'].iloc[max_level_idx]],
        y=[max_level],
        mode='markers+text',
        name='最高水位',
        marker=dict(color='#D00000', size=12, symbol='star'),
        text=[f"{max_level:.2f}米"],
        textposition="top center",
        textfont=dict(color='#D00000')
    ),
    row=1, col=1
)

# 设置图表布局
fig.update_layout(
    title={
        'text': '钱塘江流域水位48小时预测分析',
        'font': {'size': 24, 'color': '#03045E'},
        'y': 0.95,
        'x': 0.5,
        'xanchor': 'center',
        'yanchor': 'top'
    },
    paper_bgcolor='rgba(240, 249, 255, 0.8)',
    plot_bgcolor='rgba(240, 249, 255, 0.8)',
    height=600,  # 减小高度以适应iframe
    width=1000,  # 减小宽度以适应iframe
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    font=dict(family="Arial, sans-serif", size=12, color="#333333"),
    hovermode="x unified",
    margin=dict(l=50, r=50, t=100, b=50),  # 调整边距
)

# 更新x轴和y轴
fig.update_xaxes(
    title_text="时间",
    title_font=dict(size=14),
    showgrid=True,
    gridwidth=1,
    gridcolor='rgba(211, 211, 211, 0.5)',
    zeroline=False,
    row=1, col=1
)

fig.update_yaxes(
    title_text="水位 (米)",
    title_font=dict(size=14),
    showgrid=True,
    gridwidth=1,
    gridcolor='rgba(211, 211, 211, 0.5)',
    zeroline=False,
    row=1, col=1
)

fig.update_xaxes(
    title_text="时间",
    title_font=dict(size=14),
    showgrid=True,
    gridwidth=1,
    gridcolor='rgba(211, 211, 211, 0.5)',
    row=2, col=1
)

fig.update_yaxes(
    title_text="变化率 (米/小时)",
    title_font=dict(size=14),
    showgrid=True,
    gridwidth=1,
    gridcolor='rgba(211, 211, 211, 0.5)',
    zeroline=True,
    zerolinecolor='black',
    zerolinewidth=1,
    row=2, col=1
)

# 添加水位状态区域
status_annotations = [
    dict(
        x=0.02,
        y=0.95,
        xref="paper",
        yref="paper",
        text="当前状态: <b>注意</b>",
        showarrow=False,
        font=dict(family="Arial, sans-serif", size=16, color="#FF9800"),
        bgcolor="rgba(255, 255, 255, 0.8)",
        bordercolor="#FF9800",
        borderwidth=2,
        borderpad=4,
        align="left"
    )
]

fig.update_layout(annotations=status_annotations)

# 只保存HTML文件，跳过PNG生成
fig.write_html(os.path.join(public_dir, 'water_level_chart.html'))

# 不再使用kaleido生成PNG
# fig.write_image(os.path.join(public_dir, 'water_level_prediction.png'))

print("图表已生成并保存到public目录")