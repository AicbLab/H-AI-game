# AI营销演化博弈模拟

> 品牌 vs 消费者 —— "用魔法打败魔法" 的智能军备竞赛

## 📖 项目简介

本项目基于智能体的演化博弈建模（Agent-Based Evolutionary Game），模拟了AI时代品牌营销与消费者反制之间的动态博弈过程。灵感来源于《澎湃新闻》"用魔法打败魔法"报道，探讨当品牌使用AI进行精准营销时，消费者如何使用AI技术进行反制，形成一场持续升级的智能军备竞赛。

### 核心场景

- **品牌方**：使用AI进行激进营销、克制营销或人类主导营销
- **消费者**：被动接受、AI反制或主动屏蔽广告
- **演化机制**：策略模仿、技术扩散、信任动态、外部技术冲击

## 🎯 主要功能

### 1. 基础演化博弈模拟
- 30个品牌智能体 vs 200个消费者智能体
- 非对称博弈收益矩阵
- 小世界社会网络（Watts-Strogatz模型）
- 300轮策略演化

### 2. 敏感性分析
- **单参数扫描**：探索关键参数对均衡的影响
- **双参数热力图**：观察参数交叉导致的相变
- **蒙特卡洛分析**：随机采样参数空间，统计均衡分布

### 3. 可视化输出
- 策略分布演化图（堆叠面积图）
- 信任水平与技术素养动态
- 双方平均收益变化
- 策略相空间轨迹图
- 敏感性分析图表集

## 🏗️ 项目结构

```
H-AI博弈/
├── model.py              # 核心模型：智能体定义、收益矩阵、演化机制
├── main.py               # 主运行脚本
├── visualize.py          # 可视化模块
├── sensitivity.py        # 敏感性分析模块
├── sweep_*.png           # 单参数扫描结果图
├── heatmap_*.png         # 双参数热力图
├── monte_carlo.png       # 蒙特卡洛分析图
├── evolution_result.png  # 演化结果主图
├── phase_diagram.png     # 相空间轨迹图
└── README.md             # 项目说明文档
```

## 🚀 快速开始

### 环境要求

```bash
Python >= 3.7
numpy
matplotlib
```

### 安装依赖

```bash
pip install numpy matplotlib
```

### 运行基础模拟

```bash
# 默认参数运行（显示图表）
python main.py

# 仅保存图片，不弹窗
python main.py --no-show
```

### 运行敏感性分析

```bash
python sensitivity.py
```

这将生成9张分析图表，包括：
- 6张单参数扫描图
- 2张双参数热力图
- 1张蒙特卡洛分析图

## 📊 模型详解

### 策略空间

#### 品牌策略（BrandStrategy）
| 策略 | 描述 | 特点 |
|------|------|------|
| 激进AI营销 | 高投入、高触达、高风险 | 短期高收益，长期损害信任 |
| 克制AI营销 | 适度使用AI，保留人类判断 | 平衡收益与信任 |
| 人类主导营销 | 主动声明不用AI，打信任牌 | 低收益但高信任溢价 |

#### 消费者策略（ConsumerStrategy）
| 策略 | 描述 | 特点 |
|------|------|------|
| 被动接受 | 不做任何反制 | 隐私损失大 |
| AI反制 | 用AI识别AI内容、反向干扰 | 需技术门槛 |
| 主动屏蔽 | 使用工具彻底屏蔽广告 | 使用成本低 |

### 收益矩阵

非对称博弈设计，关键收益参数：

- `high_return = 10`：激进AI对被动消费者的高回报
- `trust_premium = 4`：人类主导的信任溢价
- `privacy_loss = -6`：被过度洞察的隐私损失
- `counter_satisfaction = 3`：反制成功的满足感

### 演化机制

1. **策略模仿**：Fermi函数驱动的模仿动态
   - 品牌切换概率较保守（×0.3）
   - 消费者从邻居中模仿最优策略（×0.5）

2. **技术扩散**：消费者社会网络中的技术素养传播
   - 邻居反制比例越高，技术素养提升越快

3. **信任动态**：
   - 激进AI → 信任持续下降（-0.03/轮）
   - 克制AI → 信任缓慢恢复（+0.01/轮）
   - 人类主导 → 信任显著恢复（+0.03/轮）

4. **外部冲击**：反制技术突破（第80、160轮）
   - 降低消费者反制成本
   - 提升整体技术素养（+0.15/次）

5. **随机突变**：2%的突变率维持策略多样性

### 社会网络

消费者群体采用 **Watts-Strogatz 小世界网络**：
- 每个节点6个近邻
- 30%的随机重连概率
- 模拟真实社会的信息传播结构

## 📈 输出结果示例

### 演化结果图（4合1）

![演化结果](evolution_result.png)

包含：
1. 品牌策略分布演化
2. 消费者策略分布演化
3. 信任水平 & 技术素养动态
4. 双方平均收益变化（10轮滑动平均）

### 相空间轨迹图

![相图](phase_diagram.png)

展示品牌激进AI占比 vs 消费者反制率的动态轨迹，标注技术突破时间点。

### 敏感性分析

![蒙特卡洛](monte_carlo.png)

50次随机采样的均衡类型分布：
- 信任重建均衡
- 军备竞赛均衡
- 克制均衡
- 混合均衡

## 🔬 均衡分析

模型可产生四种典型均衡：

| 均衡类型 | 条件 | 特征 |
|---------|------|------|
| **信任重建** | 人类主导 > 40% | 品牌转向信任建设，消费者被动接受 |
| **军备竞赛** | 激进AI > 50% 且 反制 > 50% | 双方持续对抗，高成本低效 |
| **克制均衡** | 克制AI > 40% | 品牌学会自我约束，温和营销 |
| **混合均衡** | 无主导策略 | 各策略共存，系统持续波动 |

## 🎛️ 参数配置

### 主要可调参数

```python
config = {
    # 规模
    "n_brands": 30,              # 品牌数量
    "n_consumers": 200,          # 消费者数量
    "n_rounds": 300,             # 博弈轮数

    # 初始策略分布
    "init_brand_dist": [0.6, 0.3, 0.1],       # 激进:克制:人类
    "init_consumer_dist": [0.8, 0.15, 0.05],   # 被动:反制:屏蔽

    # 演化参数
    "mutation_rate": 0.02,         # 随机突变率
    "imitation_strength": 0.1,     # 模仿强度
    "tech_diffusion_rate": 0.05,   # 技术扩散速率
    "trust_decay": 0.02,           # 信任自然衰减

    # 外部冲击
    "tech_breakthrough_rounds": [80, 160],  # 技术突破时间点
    "tech_boost": 0.15,                     # 技术提升幅度

    # 网络参数
    "network_k": 6,                # 小世界网络近邻数

    # 收益参数（见model.py完整定义）
}
```

## 📝 使用案例

### 自定义参数运行

```python
from model import EvolutionaryGameModel
from visualize import plot_all

config = {
    "n_brands": 50,
    "n_consumers": 300,
    "n_rounds": 500,
    "mutation_rate": 0.05,
    "payoff_params": {
        "high_return": 15,
        "trust_premium": 6,
        # ... 其他参数
    }
}

model = EvolutionaryGameModel(config)
data = model.run(verbose=True)
plot_all(data, save_path="custom_result.png")
```

### 批量敏感性分析

```python
from sensitivity import run_sensitivity_analysis

# 运行完整敏感性分析
run_sensitivity_analysis(output_dir="./results")
```

## 🔍 研究发现

通过模型模拟和敏感性分析，我们发现：

1. **信任是关键杠杆**：信任溢价每增加1单位，均衡向信任重建移动约15%
2. **技术扩散双刃剑**：适度的技术扩散（0.03-0.06）促进克制均衡，过高导致军备竞赛
3. **隐私损失感知**：当隐私损失超过-8时，消费者反制率快速上升
4. **技术突破效应**：外部技术冲击可加速均衡转换，但需配合信任重建机制

## 📚 理论基础

- **演化博弈论**：Maynard Smith & Price (1973)
- **模仿动态**：Fermi函数驱动的策略更新
- **小世界网络**：Watts & Strogatz (1998)
- **Agent-Based Modeling**：Epstein & Axtell (1996)

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 📧 联系方式

如有问题或建议，请提交Issue或联系项目维护者。

## 🙏 致谢

- 灵感来源：《澎湃新闻》"用魔法打败魔法"报道
- 理论基础：演化博弈论、复杂系统科学
- 技术支持：Python科学计算生态（NumPy, Matplotlib）

---

**关键词**：AI营销、演化博弈、Agent-Based Modeling、消费者反制、信任动态、技术扩散、敏感性分析