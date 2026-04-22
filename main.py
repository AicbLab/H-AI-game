"""
AI营销演化博弈 —— 主运行脚本

运行方式:
    python main.py              # 默认参数运行
    python main.py --no-show    # 只保存图片不弹窗
"""

import sys
import os
import random
import numpy as np

# 固定随机种子以确保可复现
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

from model import EvolutionaryGameModel
from visualize import plot_all, plot_phase_diagram, print_summary


def main():
    no_show = "--no-show" in sys.argv

    # 如果不弹窗，使用 Agg 后端
    if no_show:
        import matplotlib
        matplotlib.use('Agg')

    print("=" * 60)
    print("   AI营销演化博弈模拟")
    print("   品牌 vs 消费者 —— '用魔法打败魔法'")
    print("=" * 60)

    # ---- 模型配置 ----
    config = {
        # 规模
        "n_brands": 30,
        "n_consumers": 200,
        "n_rounds": 300,

        # 初始策略分布
        "init_brand_dist": [0.6, 0.3, 0.1],       # 激进:克制:人类
        "init_consumer_dist": [0.8, 0.15, 0.05],   # 被动:反制:屏蔽

        # 演化参数
        "mutation_rate": 0.02,
        "imitation_strength": 0.1,
        "tech_diffusion_rate": 0.05,
        "trust_decay": 0.02,

        # 外部冲击
        "tech_breakthrough_rounds": [80, 160],
        "tech_boost": 0.15,

        # 网络参数
        "network_k": 6,

        # 收益参数
        "payoff_params": {
            "high_return": 10,
            "mid_return": 5,
            "low_return": 2,
            "zero_return": 0,
            "trust_premium": 4,
            "privacy_loss": -6,
            "counter_satisfaction": 3,
            "block_cost": -1,
            "ai_counter_cost": -2,
        }
    }

    # ---- 运行模拟 ----
    print("\n正在初始化模型...")
    model = EvolutionaryGameModel(config)

    print("开始模拟博弈...\n")
    data = model.run(verbose=True)

    # ---- 输出结果 ----
    print_summary(data)

    # ---- 保存图表 ----
    output_dir = os.path.dirname(os.path.abspath(__file__))

    print("\n正在生成图表...")
    plot_all(data, save_path=os.path.join(output_dir, "evolution_result.png"))
    plot_phase_diagram(data, save_path=os.path.join(output_dir, "phase_diagram.png"))

    print("\n模拟完成！")


if __name__ == "__main__":
    main()
