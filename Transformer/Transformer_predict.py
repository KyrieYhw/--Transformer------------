import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import os
import time
from datetime import datetime, timedelta

# 设置随机种子以确保结果可重现
torch.manual_seed(42)
np.random.seed(42)

# 检查是否有可用的GPU
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"使用设备: {device}")

# 数据加载和预处理类
class RiverDataProcessor:
    def __init__(self, data_path, seq_length=24, pred_length=24, step=1, test_size=0.2):
        """
        初始化数据处理器
        
        参数:
        data_path: CSV数据文件路径
        seq_length: 输入序列长度（小时）
        pred_length: 预测序列长度（小时）
        step: 预测步长（小时）
        test_size: 测试集比例
        """
        self.data_path = data_path
        self.seq_length = seq_length
        self.pred_length = pred_length
        self.step = step
        self.test_size = test_size
        self.scalers = {}
        
        # 加载数据
        self.df = pd.read_csv(data_path, index_col=0, parse_dates=True)
        print(f"数据加载完成，形状: {self.df.shape}")
        
        # 特征列和目标列
        self.feature_columns = ['water_level', 'rainfall', 'temperature', 
                               'humidity', 'wind_speed', 'air_pressure', 
                               'turbidity', 'flow_speed']
        self.target_column = 'water_level'
        
    def preprocess_data(self):
        """预处理数据：归一化和序列创建"""
        # 对每个特征进行归一化
        normalized_data = {}
        for col in self.feature_columns:
            scaler = MinMaxScaler(feature_range=(0, 1))
            normalized_data[col] = scaler.fit_transform(self.df[col].values.reshape(-1, 1)).flatten()
            self.scalers[col] = scaler
        
        # 创建输入序列和目标序列
        X, y = [], []
        for i in range(len(self.df) - self.seq_length - self.pred_length + 1):
            # 输入序列：所有特征
            features = []
            for col in self.feature_columns:
                features.append(normalized_data[col][i:i+self.seq_length])
            X.append(np.column_stack(features))
            
            # 目标序列：未来水位
            target = normalized_data[self.target_column][i+self.seq_length:i+self.seq_length+self.pred_length]
            y.append(target)
        
        X = np.array(X)
        y = np.array(y)
        
        # 划分训练集和测试集
        train_size = int(len(X) * (1 - self.test_size))
        X_train, X_test = X[:train_size], X[train_size:]
        y_train, y_test = y[:train_size], y[train_size:]
        
        # 转换为PyTorch张量
        X_train = torch.FloatTensor(X_train)
        y_train = torch.FloatTensor(y_train)
        X_test = torch.FloatTensor(X_test)
        y_test = torch.FloatTensor(y_test)
        
        print(f"训练集形状: X={X_train.shape}, y={y_train.shape}")
        print(f"测试集形状: X={X_test.shape}, y={y_test.shape}")
        
        return X_train, y_train, X_test, y_test
    
    def inverse_transform(self, data):
        """将归一化的数据转换回原始尺度"""
        return self.scalers[self.target_column].inverse_transform(data.reshape(-1, 1)).flatten()

# 自定义数据集类
class RiverDataset(Dataset):
    def __init__(self, features, targets):
        self.features = features
        self.targets = targets
        
    def __len__(self):
        return len(self.features)
    
    def __getitem__(self, idx):
        return self.features[idx], self.targets[idx]

# Transformer模型定义
class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=5000):
        super(PositionalEncoding, self).__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-np.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0).transpose(0, 1)
        self.register_buffer('pe', pe)

    def forward(self, x):
        return x + self.pe[:x.size(0), :]

class TransformerModel(nn.Module):
    def __init__(self, input_dim, d_model, nhead, num_encoder_layers, num_decoder_layers, 
                 dim_feedforward, output_dim, dropout=0.1):
        super(TransformerModel, self).__init__()
        self.input_dim = input_dim
        self.d_model = d_model
        
        # 输入特征映射到模型维度
        self.input_projection = nn.Linear(input_dim, d_model)
        
        # 位置编码
        self.pos_encoder = PositionalEncoding(d_model)
        
        # Transformer编码器和解码器
        self.transformer = nn.Transformer(
            d_model=d_model,
            nhead=nhead,
            num_encoder_layers=num_encoder_layers,
            num_decoder_layers=num_decoder_layers,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=False
        )
        
        # 输出映射
        self.output_projection = nn.Linear(d_model, output_dim)
        
        self.init_weights()
        
    def init_weights(self):
        initrange = 0.1
        self.input_projection.weight.data.uniform_(-initrange, initrange)
        self.output_projection.weight.data.uniform_(-initrange, initrange)
        
    def forward(self, src, tgt):
        # src: [seq_len, batch_size, input_dim]
        # tgt: [tgt_len, batch_size, output_dim]
        
        # 将输入特征映射到模型维度
        src = self.input_projection(src)
        
        # 确保目标输入具有正确的特征维度
        if tgt.size(-1) != self.d_model:
            # 如果目标是单变量的，扩展它以匹配输入维度
            if tgt.size(-1) == 1:
                # 创建一个与src相同特征维度的零张量
                expanded_tgt = torch.zeros(tgt.size(0), tgt.size(1), self.input_dim).to(device)
                # 将水位值（第一个特征）设置为目标值
                expanded_tgt[:, :, 0:1] = tgt
                tgt = expanded_tgt
            
            # 现在将扩展后的目标投影到模型维度
            tgt = self.input_projection(tgt)
        
        # 添加位置编码
        src = self.pos_encoder(src)
        tgt = self.pos_encoder(tgt)
        
        # 创建掩码
        src_mask = None
        tgt_mask = self.generate_square_subsequent_mask(tgt.size(0)).to(device)
        
        # Transformer前向传播
        output = self.transformer(src, tgt, src_mask, tgt_mask)
        
        # 输出映射
        output = self.output_projection(output)
        
        return output
    
    def generate_square_subsequent_mask(self, sz):
        mask = (torch.triu(torch.ones(sz, sz)) == 1).transpose(0, 1)
        mask = mask.float().masked_fill(mask == 0, float('-inf')).masked_fill(mask == 1, float(0.0))
        return mask
    
    def predict(self, src, pred_len):
        """生成预测序列"""
        self.eval()
        with torch.no_grad():
            # 初始化目标序列为源序列的最后一个时间步
            last_step = src[-1:, :, :]
            
            # 创建初始目标序列 - 使用与输入相同的特征维度
            tgt = torch.zeros(1, src.size(1), src.size(2)).to(device)
            tgt[:, :, 0:1] = last_step[:, :, 0:1]  # 只复制水位值
            
            # 逐步预测
            outputs = []
            for i in range(pred_len):
                # 使用当前目标序列进行预测
                output = self.forward(src, tgt)
                
                # 获取最新的预测结果
                next_item = output[-1:, :, :]
                
                # 创建下一个输入步骤
                next_step = torch.zeros(1, src.size(1), src.size(2)).to(device)
                next_step[:, :, 0:1] = next_item  # 设置预测的水位
                
                # 将预测结果添加到目标序列
                tgt = torch.cat([tgt, next_step], dim=0)
                
                # 保存预测结果
                outputs.append(next_item)
            
            # 将所有预测结果拼接起来
            outputs = torch.cat(outputs, dim=0)
            
            return outputs

# 训练函数
def train_model(model, train_loader, val_loader, criterion, optimizer, num_epochs, scheduler=None, threshold=0.001, patience=10):
    """
    训练模型
    
    参数:
    threshold: 损失收敛阈值，当验证损失低于此值时提前终止训练
    patience: 早停耐心值，连续多少个epoch验证损失没有改善时终止训练
    """
    train_losses = []
    val_losses = []
    best_val_loss = float('inf')
    best_model_state = None
    no_improvement_count = 0
    
    for epoch in range(num_epochs):
        start_time = time.time()
        
        # 训练阶段
        model.train()
        train_loss = 0
        for batch_idx, (features, targets) in enumerate(train_loader):
            features = features.permute(1, 0, 2).to(device)  # [seq_len, batch_size, input_dim]
            targets = targets.permute(1, 0).unsqueeze(-1).to(device)  # [pred_len, batch_size, 1]
            
            # 创建解码器输入（移位目标）
            decoder_input = torch.zeros_like(targets).to(device)
            if targets.size(0) > 1:
                decoder_input[:-1] = targets[1:]  # 将目标序列向前移动一步
            
            # 前向传播
            outputs = model(features, decoder_input)
            
            # 计算损失
            loss = criterion(outputs, targets)
            
            # 反向传播和优化
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            train_loss += loss.item()
            
            if batch_idx % 100 == 0:
                print(f"Epoch {epoch+1}/{num_epochs}, Batch {batch_idx}/{len(train_loader)}, Loss: {loss.item():.6f}")
        
        train_loss /= len(train_loader)
        train_losses.append(train_loss)
        
        # 验证阶段
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for features, targets in val_loader:
                features = features.permute(1, 0, 2).to(device)
                targets = targets.permute(1, 0).unsqueeze(-1).to(device)
                
                # 使用预测函数生成序列
                outputs = model.predict(features, targets.size(0))
                
                # 计算损失
                loss = criterion(outputs, targets)
                val_loss += loss.item()
        
        val_loss /= len(val_loader)
        val_losses.append(val_loss)
        
        # 更新学习率
        if scheduler:
            scheduler.step(val_loss)
        
        # 保存最佳模型
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model_state = model.state_dict().copy()
            no_improvement_count = 0
        else:
            no_improvement_count += 1
        
        elapsed_time = time.time() - start_time
        print(f"Epoch {epoch+1}/{num_epochs} completed in {elapsed_time:.2f}s - "
              f"Train Loss: {train_loss:.6f}, Val Loss: {val_loss:.6f}")
        
        # 检查是否达到收敛阈值
        if val_loss < threshold:
            print(f"验证损失 {val_loss:.6f} 低于阈值 {threshold}，提前终止训练")
            break
        
        # 检查早停条件
        if no_improvement_count >= patience:
            print(f"验证损失连续 {patience} 个epoch没有改善，提前终止训练")
            break
    
    # 加载最佳模型
    model.load_state_dict(best_model_state)
    
    return model, train_losses, val_losses

# 主函数
def main():
    # 数据路径
    data_path = 'f:/桌面/Projects/river_data/qiantang_river_data.csv'
    
    # 模型参数
    input_seq_length = 48  # 输入序列长度（小时）
    pred_seq_length = 24   # 预测序列长度（小时）
    step_minutes = 60      # 预测步长（分钟）
    
    # 初始化数据处理器
    processor = RiverDataProcessor(
        data_path=data_path,
        seq_length=input_seq_length,
        pred_length=pred_seq_length,
        step=int(step_minutes/60)
    )
    
    # 预处理数据
    X_train, y_train, X_test, y_test = processor.preprocess_data()
    
    # 创建数据加载器
    train_size = int(0.8 * len(X_train))
    X_val, y_val = X_train[train_size:], y_train[train_size:]
    X_train, y_train = X_train[:train_size], y_train[:train_size]
    
    train_dataset = RiverDataset(X_train, y_train)
    val_dataset = RiverDataset(X_val, y_val)
    test_dataset = RiverDataset(X_test, y_test)
    
    batch_size = 32
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size)
    test_loader = DataLoader(test_dataset, batch_size=batch_size)
    
    # 模型超参数
    input_dim = X_train.shape[2]  # 输入特征维度
    output_dim = 1                # 输出维度（水位）
    d_model = 128                 # 模型维度
    nhead = 8                     # 注意力头数
    num_encoder_layers = 3        # 编码器层数
    num_decoder_layers = 3        # 解码器层数
    dim_feedforward = 512         # 前馈网络维度
    dropout = 0.1                 # Dropout率
    
    # 初始化模型
    model = TransformerModel(
        input_dim=input_dim,
        d_model=d_model,
        nhead=nhead,
        num_encoder_layers=num_encoder_layers,
        num_decoder_layers=num_decoder_layers,
        dim_feedforward=dim_feedforward,
        output_dim=output_dim,
        dropout=dropout
    ).to(device)
    
    # 打印模型结构
    print(model)
    
    # 定义损失函数和优化器
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=5)
    
    # 训练模型
    num_epochs = 50
    threshold_value = 0.001  # 损失收敛阈值
    model, train_losses, val_losses = train_model(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        criterion=criterion,
        optimizer=optimizer,
        num_epochs=num_epochs,
        scheduler=scheduler,
        threshold=threshold_value,
        patience=2
    )
    
    # 保存模型
    torch.save(model.state_dict(), 'f:/桌面/Projects/Transformer/best_model.pt')
    print("模型已保存至 f:/桌面/Projects/Transformer/best_model.pt")
    
    # 保存训练历史
    training_history = {
        'train_losses': train_losses,
        'val_losses': val_losses
    }
    np.save('f:/桌面/Projects/Transformer/training_history.npy', training_history)
    print("训练历史已保存至 f:/桌面/Projects/Transformer/training_history.npy")
    
    # 生成测试集预测结果
    model.eval()
    all_predictions = []
    all_targets = []
    
    with torch.no_grad():
        for features, targets in test_loader:
            features = features.permute(1, 0, 2).to(device)
            targets = targets.permute(1, 0).unsqueeze(-1).to(device)
            
            # 使用预测函数生成序列
            outputs = model.predict(features, targets.size(0))
            
            # 将预测结果和实际值添加到列表中
            all_predictions.append(outputs.cpu().numpy())
            all_targets.append(targets.cpu().numpy())
    
    # 将列表转换为数组
    all_predictions = np.concatenate(all_predictions, axis=1).squeeze(-1)  # [pred_len, total_samples]
    all_targets = np.concatenate(all_targets, axis=1).squeeze(-1)  # [pred_len, total_samples]
    
    # 转换回原始尺度
    predictions_orig = np.array([processor.inverse_transform(pred) for pred in all_predictions])
    targets_orig = np.array([processor.inverse_transform(act) for act in all_targets])
    
    # 保存预测结果
    prediction_data = {
        'predictions': predictions_orig,
        'targets': targets_orig
    }
    np.save('f:/桌面/Projects/prediction_results.npy', prediction_data)
    print("预测结果已保存至 f:/桌面/Projects/prediction_results.npy")
    
    # 预测未来水位
    # 使用测试集的最后一个序列作为输入
    last_sequence = X_test[-1].unsqueeze(0)  # [1, seq_len, input_dim]
    
    # 预测未来24小时的水位，步长为30分钟
    future_water_levels = predict_future(
        model=model,
        last_sequence=last_sequence,
        processor=processor,
        pred_hours=24,
        step_minutes=30
    )
    
    # 创建时间索引
    last_date = processor.df.index[-1]
    future_dates = [last_date + timedelta(hours=i+1) for i in range(len(future_water_levels))]
    
    # 输出预测结果
    future_df = pd.DataFrame({
        'datetime': future_dates,
        'predicted_water_level': future_water_levels
    })
    future_df.set_index('datetime', inplace=True)
    future_df.to_csv('f:/桌面/Projects/future_water_level_prediction.csv')
    print("未来水位预测数据已保存至 f:/桌面/Projects/future_water_level_prediction.csv")
    
    print("预测完成！")

# 预测未来水位函数
def predict_future(model, last_sequence, processor, pred_hours=24, step_minutes=60):
    """预测未来水位"""
    model.eval()
    
    # 确保输入序列形状正确
    if len(last_sequence.shape) == 2:
        last_sequence = last_sequence.unsqueeze(0)  # 添加批次维度
    
    # 将输入序列移到设备上
    last_sequence = last_sequence.to(device)
    
    # 计算预测步数
    steps = int(pred_hours * 60 / step_minutes)
    
    # 使用模型预测未来序列
    with torch.no_grad():
        # 转换为模型输入格式 [seq_len, batch_size, input_dim]
        src = last_sequence.permute(1, 0, 2)
        
        # 预测未来序列
        future_sequence = model.predict(src, steps)
        
        # 转换回 [steps, batch_size, 1]
        future_sequence = future_sequence.cpu().numpy()
    
    # 转换回原始尺度
    future_water_levels = processor.inverse_transform(future_sequence[:, 0, 0])
    
    return future_water_levels

if __name__ == "__main__":
    main()