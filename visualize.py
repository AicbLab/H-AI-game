"""
可视化模块：绘制演化博弈的各类图表
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False


def plot_all(data, save_path=None):
    """绘制完整的4合1分析图"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle("AI营销演化博弈模拟结果", fontsize=18, fontweight='bold', y=0.98)

    rounds = range(1, len(data["brand_strategy_dist"]) + 1)

    # ---- 图1: 品牌策略演化 ----
    ax1 = axes[0, 0]
    brand_data = np.array(data["brand_strategy_dist"])
    ax1.stackplot(rounds,
                  brand_data[:, 0], brand_data[:, 1], brand_data[:, 2],
                  labels=["激进AI营销", "克制AI营销", "人类主导营销"],
                  colors=["#e74c3c", "#f39c12", "#27ae60"],
                  alpha=0.8)
    ax1.set_title("品牌策略分布演化", fontsize=14, fontweight='bold')
    ax1.set_xlabel("博弈轮次")
    ax1.set_ylabel("策略占比")
    ax1.set_ylim(0, 1)
    ax1.legend(loc="center right", fontsize=9)
    ax1.grid(alpha=0.3)

    # 标注技术突破时间点
    for t in [80, 160]:
        if t < len(rounds):
            ax1.axvline(x=t, color='blue', linestyle='--', alpha=0.5, linewidth=1)
            ax1.text(t + 2, 0.95, f'技术突破', fontsize=8, color='blue', alpha=0.7)

    # ---- 图2: 消费者策略演化 ----
    ax2 = axes[0, 1]
    consumer_data = np.array(data["consumer_strategy_dist"])
    ax2.stackplot(rounds,
                  consumer_data[:, 0], consumer_data[:, 1], consumer_data[:, 2],
                  labels=["被动接受", "AI反制", "主动屏蔽"],
                  colors=["#95a5a6", "#3498db", "#8e44ad"],
                  alpha=0.8)
    ax2.set_title("消费者策略分布演化", fontsize=14, fontweight='bold')
    ax2.set_xlabel("博弈轮次")
    ax2.set_ylabel("策略占比")
    ax2.set_ylim(0, 1)
    ax2.legend(loc="center right", fontsize=9)
    ax2.grid(alpha=0.3)

    for t in [80, 160]:
        if t < len(rounds):
            ax2.axvline(x=t, color='blue', linestyle='--', alpha=0.5, linewidth=1)

    # ---- 图3: 信任 & 技术素养动态 ----
    ax3 = axes[1, 0]
    ax3.plot(rounds, data["avg_trust"], color="#e74c3c", linewidth=2, label="平均品牌信任")
    ax3.plot(rounds, data["avg_tech_literacy"], color="#3498db", linewidth=2, label="平均消费者技术素养")
    ax3.set_title("信任水平 & 技术素养演化", fontsize=14, fontweight='bold')
    ax3.set_xlabel("博弈轮次")
    ax3.set_ylabel("水平值")
    ax3.set_ylim(0, 1)
    ax3.legend(fontsize=10)
    ax3.grid(alpha=0.3)

    # 标注关键阶段
    ax3.axhspan(0, 0.3, alpha=0.05, color='red', label='_nolegend_')
    ax3.text(5, 0.15, '信任危机区', fontsize=9, color='red', alpha=0.5)

    for t in [80, 160]:
        if t < len(rounds):
            ax3.axvline(x=t, color='blue', linestyle='--', alpha=0.5, linewidth=1)

    # ---- 图4: 双方平均收益 ----
    ax4 = axes[1, 1]
    # 平滑处理
    window = 10
    brand_payoff_smooth = np.convolve(data["avg_brand_payoff"],
                                       np.ones(window)/window, mode='valid')
    consumer_payoff_smooth = np.convolve(data["avg_consumer_payoff"],
                                          np.ones(window)/window, mode='valid')
    smooth_rounds = range(window, len(data["avg_brand_payoff"]) + 1)

    ax4.plot(smooth_rounds, brand_payoff_smooth, color="#e67e22", linewidth=2, label="品牌平均收益")
    ax4.plot(smooth_rounds, consumer_payoff_smooth, color="#2ecc71", linewidth=2, label="消费者平均收益")
    ax4.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
    ax4.set_title("双方平均收益变化 (10轮滑动平均)", fontsize=14, fontweight='bold')
    ax4.set_xlabel("博弈轮次")
    ax4.set_ylabel("平均收益")
    ax4.legend(fontsize=10)
    ax4.grid(alpha=0.3)

    plt.tight_layout(rect=[0, 0, 1, 0.95])

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"图表已保存至: {save_path}")

    plt.show()


def plot_phase_diagram(data, save_path=None):
    """绘制策略相空间轨迹（品牌激进AI占比 vs 消费者反制占比）"""
    fig, ax = plt.subplots(figsize=(10, 8))

    brand_aggressive = [d[0] for d in data["brand_strategy_dist"]]
    consumer_counter = [d[1] + d[2] for d in data["consumer_strategy_dist"]]  # 反制+屏蔽

    n = len(brand_aggressive)
    colors = plt.cm.viridis(np.linspace(0, 1, n))

    for i in range(n - 1):
        ax.plot([brand_aggressive[i], brand_aggressive[i+1]],
                [consumer_counter[i], consumer_counter[i+1]],
                color=colors[i], linewidth=1.5, alpha=0.7)

    # 标注起点和终点
    ax.scatter(brand_aggressive[0], consumer_counter[0],
               color='red', s=150, zorder=5, marker='o', label=f'起点 (Round 1)')
    ax.scatter(brand_aggressive[-1], consumer_counter[-1],
               color='blue', s=150, zorder=5, marker='*', label=f'终点 (Round {n})')

    # 标注关键时间点
    for t in [80, 160]:
        if t < n:
            ax.scatter(brand_aggressive[t], consumer_counter[t],
                       color='green', s=100, zorder=5, marker='^')
            ax.annotate(f'Round {t}\n(技术突破)',
                       (brand_aggressive[t], consumer_counter[t]),
                       textcoords="offset points", xytext=(10, 10), fontsize=9)

    ax.set_xlabel("品牌激进AI营销占比", fontsize=13)
    ax.set_ylabel("消费者反制率 (AI反制 + 屏蔽)", fontsize=13)
    ax.set_title("策略演化相空间轨迹", fontsize=16, fontweight='bold')
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.legend(fontsize=11)
    ax.grid(alpha=0.3)

    # 添加颜色条表示时间
    sm = plt.cm.ScalarMappable(cmap='viridis', norm=plt.Normalize(vmin=1, vmax=n))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, label='博弈轮次')

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"相图已保存至: {save_path}")

    plt.show()


def print_summary(data):
    """打印模拟结果摘要"""
    n = len(data["brand_strategy_dist"])

    print("\n" + "=" * 60)
    print("          AI营销演化博弈 —— 模拟结果摘要")
    print("=" * 60)

    # 初始状态
    bd_init = data["brand_strategy_dist"][0]
    cd_init = data["consumer_strategy_dist"][0]
    print(f"\n【初始状态 (Round 1)】")
    print(f"  品牌: 激进AI {bd_init[0]:.1%} | 克制AI {bd_init[1]:.1%} | 人类主导 {bd_init[2]:.1%}")
    print(f"  消费者: 被动 {cd_init[0]:.1%} | AI反制 {cd_init[1]:.1%} | 屏蔽 {cd_init[2]:.1%}")
    print(f"  信任水平: {data['avg_trust'][0]:.3f}")

    # 最终状态
    bd_final = data["brand_strategy_dist"][-1]
    cd_final = data["consumer_strategy_dist"][-1]
    print(f"\n【最终状态 (Round {n})】")
    print(f"  品牌: 激进AI {bd_final[0]:.1%} | 克制AI {bd_final[1]:.1%} | 人类主导 {bd_final[2]:.1%}")
    print(f"  消费者: 被动 {cd_final[0]:.1%} | AI反制 {cd_final[1]:.1%} | 屏蔽 {cd_final[2]:.1%}")
    print(f"  信任水平: {data['avg_trust'][-1]:.3f}")
    print(f"  技术素养: {data['avg_tech_literacy'][-1]:.3f}")

    # 判断均衡类型
    print(f"\n【均衡分析】")
    if bd_final[2] > 0.4:
        print("  → 趋向「信任重建均衡」：人类主导营销成为主流")
    elif bd_final[0] > 0.5 and cd_final[1] + cd_final[2] > 0.5:
        print("  → 陷入「军备竞赛均衡」：双方持续对抗，高成本低效")
    elif bd_final[1] > 0.4:
        print("  → 趋向「克制均衡」：品牌学会自我约束")
    else:
        print("  → 混合策略均衡：各策略共存，系统持续波动")

    print("=" * 60)
