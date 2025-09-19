import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_squared_error, mean_absolute_error
import os
from datetime import datetime, timedelta

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False    # 用来正常显示负号

def calculate_nse(observed, simulated):
    """计算Nash-Sutcliffe效率系数 (NSE)"""
    # NSE = 1 - sum((obs-sim)^2) / sum((obs-mean(obs))^2)
    numerator = np.sum((observed - simulated) ** 2)
    denominator = np.sum((observed - np.mean(observed)) ** 2)
    return 1 - (numerator / denominator)

def calculate_peak_error(observed, simulated):
    """计算峰值误差"""
    observed_peak = np.max(observed)
    simulated_peak = np.max(simulated)
    peak_error = simulated_peak - observed_peak
    peak_error_percent = (peak_error / observed_peak) * 100
    
    return {
        'observed_peak': observed_peak,
        'simulated_peak': simulated_peak,
        'peak_error': peak_error,
        'peak_error_percent': peak_error_percent
    }

def plot_loss_curve(train_losses, val_losses, save_path='loss_curve.png'):
    """绘制训练和验证损失曲线"""
    plt.figure(figsize=(10, 6))
    plt.plot(train_losses, label='训练损失')
    plt.plot(val_losses, label='验证损失')
    plt.title('训练和验证损失曲线')
    plt.xlabel('Epoch')
    plt.ylabel('损失')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"损失曲线已保存至 {save_path}")

def plot_sample_predictions(predictions, targets, num_samples=5, save_path='sample_predictions.png'):
    """绘制典型样本预测可视化"""
    # 随机选择样本
    total_samples = predictions.shape[1]
    sample_indices = np.random.choice(total_samples, min(num_samples, total_samples), replace=False)
    
    plt.figure(figsize=(15, 10))
    for i, idx in enumerate(sample_indices):
        plt.subplot(num_samples, 1, i+1)
        plt.plot(targets[:, idx], 'b-', label='实际水位')
        plt.plot(predictions[:, idx], 'r-', label='预测水位')
        plt.title(f'样本 {idx} 预测结果')
        plt.xlabel('时间 (小时)')
        plt.ylabel('水位 (米)')
        plt.legend()
        plt.grid(True)
    
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"样本预测可视化已保存至 {save_path}")

def plot_error_distribution(predictions, targets, save_path='error_distribution.png'):
    """绘制误差分布直方图"""
    # 计算误差
    errors = (predictions - targets).flatten()
    
    plt.figure(figsize=(10, 6))
    sns.histplot(errors, kde=True)
    plt.title('预测误差分布')
    plt.xlabel('误差 (米)')
    plt.ylabel('频率')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"误差分布直方图已保存至 {save_path}")

def calculate_metrics(predictions, targets):
    """计算评估指标"""
    # 展平数组以计算整体指标
    flat_predictions = predictions.flatten()
    flat_targets = targets.flatten()
    
    # 计算指标
    mse = mean_squared_error(flat_targets, flat_predictions)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(flat_targets, flat_predictions)
    nse = calculate_nse(flat_targets, flat_predictions)
    
    # 计算峰值误差
    peak_errors = []
    for i in range(predictions.shape[1]):
        peak_error = calculate_peak_error(targets[:, i], predictions[:, i])
        peak_errors.append(peak_error)
    
    # 计算平均峰值误差
    avg_peak_error = np.mean([pe['peak_error'] for pe in peak_errors])
    avg_peak_error_percent = np.mean([pe['peak_error_percent'] for pe in peak_errors])
    
    metrics = {
        'rmse': rmse,
        'mae': mae,
        'nse': nse,
        'avg_peak_error': avg_peak_error,
        'avg_peak_error_percent': avg_peak_error_percent
    }
    
    return metrics

def save_metrics(metrics, save_path='metrics.txt'):
    """保存评估指标到文本文件"""
    with open(save_path, 'w') as f:
        f.write("水位预测评估指标\n")
        f.write("=" * 30 + "\n")
        f.write(f"RMSE: {metrics['rmse']:.4f} 米\n")
        f.write(f"MAE: {metrics['mae']:.4f} 米\n")
        f.write(f"NSE: {metrics['nse']:.4f}\n")
        f.write(f"平均峰值误差: {metrics['avg_peak_error']:.4f} 米\n")
        f.write(f"平均峰值误差百分比: {metrics['avg_peak_error_percent']:.2f}%\n")
    
    print(f"评估指标已保存至 {save_path}")

def plot_future_prediction(future_data, recent_data=None, save_path='future_prediction.png'):
    """绘制未来水位预测图"""
    plt.figure(figsize=(12, 6))
    
    # 绘制预测水位
    plt.plot(future_data.index, future_data['predicted_water_level'], 'r-', marker='o', label='预测水位')
    
    # 如果有历史数据，也绘制出来
    if recent_data is not None:
        plt.plot(recent_data.index, recent_data['water_level'], 'b-', label='历史水位')
    
    plt.title('未来24小时钱塘江水位预测')
    plt.xlabel('时间')
    plt.ylabel('水位 (米)')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"未来水位预测图已保存至 {save_path}")

def main():
    """主函数"""
    # 加载训练历史
    training_history = np.load('f:/桌面/Projects/Transformer/training_history.npy', allow_pickle=True).item()
    train_losses = training_history['train_losses']
    val_losses = training_history['val_losses']
    
    # 加载预测结果
    prediction_data = np.load('f:/桌面/Projects/Transformer/prediction_results.npy', allow_pickle=True).item()
    predictions = prediction_data['predictions']
    targets = prediction_data['targets']
    
    # 加载未来预测数据
    future_df = pd.read_csv('f:/桌面/Projects/future_water_level_prediction.csv', index_col=0, parse_dates=True)
    
    # 加载原始数据以获取最近的历史水位
    original_data = pd.read_csv('f:/桌面/Projects/river_data/qiantang_river_data.csv', index_col=0, parse_dates=True)
    recent_data = original_data.iloc[-24:]  # 最近24小时的数据
    
    # 创建输出目录
    output_dir = 'f:/桌面/Projects/visualization_results'
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. 绘制训练/验证损失折线图
    plot_loss_curve(
        train_losses, 
        val_losses, 
        save_path=f'{output_dir}/loss_curve.png'
    )
    
    # 2. 计算评估指标
    metrics = calculate_metrics(predictions, targets)
    save_metrics(metrics, save_path=f'{output_dir}/metrics.txt')
    
    # 3. 绘制典型样本预测可视化
    plot_sample_predictions(
        predictions, 
        targets, 
        num_samples=5, 
        save_path=f'{output_dir}/sample_predictions.png'
    )
    
    # 4. 绘制误差分布直方图
    plot_error_distribution(
        predictions, 
        targets, 
        save_path=f'{output_dir}/error_distribution.png'
    )
    
    # 5. 绘制未来预测图
    plot_future_prediction(
        future_df, 
        recent_data, 
        save_path=f'{output_dir}/future_prediction.png'
    )
    
    print("可视化完成！所有结果已保存至", output_dir)

if __name__ == "__main__":
    main()