"""
敏感性分析模块 —— 探索关键参数对演化均衡的影响

分析维度：
1. 单参数扫描：固定其他参数，逐一变化关键参数
2. 双参数热力图：两两参数交叉，观察均衡相变
3. 蒙特卡洛分析：随机采样参数空间，统计均衡分布
"""

import random
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from copy import deepcopy
from collections import defaultdict

matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False

from model import EvolutionaryGameModel

# 基准配置
BASE_CONFIG = {
    "n_brands": 30,
    "n_consumers": 200,
    "n_rounds": 200,
    "init_brand_dist": [0.6, 0.3, 0.1],
    "init_consumer_dist": [0.8, 0.15, 0.05],
    "mutation_rate": 0.02,
    "imitation_strength": 0.1,
    "tech_diffusion_rate": 0.05,
    "trust_decay": 0.02,
    "tech_breakthrough_rounds": [80, 160],
    "tech_boost": 0.15,
    "network_k": 6,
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


def make_config(overrides=None, payoff_overrides=None):
    """基于基准配置生成变体"""
    cfg = deepcopy(BASE_CONFIG)
    if overrides:
        for k, v in overrides.items():
            cfg[k] = v
    if payoff_overrides:
        for k, v in payoff_overrides.items():
            cfg["payoff_params"][k] = v
    return cfg


def run_single(config, seed=None):
    """运行单次模拟，返回最终状态指标"""
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    model = EvolutionaryGameModel(config)
    data = model.run(verbose=False)

    # 取最后20轮的平均作为稳态
    n = len(data["brand_strategy_dist"])
    tail = max(1, n - 20)

    bd = np.mean(data["brand_strategy_dist"][tail:], axis=0)
    cd = np.mean(data["consumer_strategy_dist"][tail:], axis=0)
    trust = np.mean(data["avg_trust"][tail:])
    tech = np.mean(data["avg_tech_literacy"][tail:])

    return {
        "brand_aggressive": bd[0],
        "brand_restrained": bd[1],
        "brand_human": bd[2],
        "consumer_passive": cd[0],
        "consumer_counter": cd[1],
        "consumer_block": cd[2],
        "trust": trust,
        "tech_literacy": tech,
    }


# ============================================================
# 1. 单参数扫描
# ============================================================

def sweep_single_param(param_name, values, is_payoff=False, n_seeds=3):
    """单参数扫描"""
    results = defaultdict(list)

    for val in values:
        for seed in range(n_seeds):
            if is_payoff:
                cfg = make_config(payoff_overrides={param_name: val})
            else:
                cfg = make_config(overrides={param_name: val})

            r = run_single(cfg, seed=seed + 42)
            for k, v in r.items():
                results[(val, k)].append(v)

    # 取平均
    avg_results = {}
    for (val, metric), vals in results.items():
        if val not in avg_results:
            avg_results[val] = {}
        avg_results[val][metric] = np.mean(vals)

    return avg_results


def plot_single_sweep(param_name, values, results, label_cn, save_path=None):
    """绘制单参数扫描结果"""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle(f"敏感性分析：{label_cn} 的影响", fontsize=16, fontweight='bold')

    # 图1: 品牌策略
    ax1 = axes[0]
    ax1.plot(values, [results[v]["brand_aggressive"] for v in values],
             'r-o', label="激进AI", linewidth=2, markersize=5)
    ax1.plot(values, [results[v]["brand_restrained"] for v in values],
             'orange', marker='s', label="克制AI", linewidth=2, markersize=5)
    ax1.plot(values, [results[v]["brand_human"] for v in values],
             'g-^', label="人类主导", linewidth=2, markersize=5)
    ax1.set_xlabel(label_cn, fontsize=12)
    ax1.set_ylabel("策略占比", fontsize=12)
    ax1.set_title("品牌策略均衡", fontsize=13)
    ax1.legend(fontsize=9)
    ax1.grid(alpha=0.3)
    ax1.set_ylim(-0.05, 1.05)

    # 图2: 消费者策略
    ax2 = axes[1]
    ax2.plot(values, [results[v]["consumer_passive"] for v in values],
             'gray', marker='o', label="被动", linewidth=2, markersize=5)
    ax2.plot(values, [results[v]["consumer_counter"] for v in values],
             'b-s', label="AI反制", linewidth=2, markersize=5)
    ax2.plot(values, [results[v]["consumer_block"] for v in values],
             'purple', marker='^', label="屏蔽", linewidth=2, markersize=5)
    ax2.set_xlabel(label_cn, fontsize=12)
    ax2.set_ylabel("策略占比", fontsize=12)
    ax2.set_title("消费者策略均衡", fontsize=13)
    ax2.legend(fontsize=9)
    ax2.grid(alpha=0.3)
    ax2.set_ylim(-0.05, 1.05)

    # 图3: 信任 & 技术素养
    ax3 = axes[2]
    ax3.plot(values, [results[v]["trust"] for v in values],
             'r-o', label="信任水平", linewidth=2, markersize=5)
    ax3.plot(values, [results[v]["tech_literacy"] for v in values],
             'b-s', label="技术素养", linewidth=2, markersize=5)
    ax3.set_xlabel(label_cn, fontsize=12)
    ax3.set_ylabel("水平值", fontsize=12)
    ax3.set_title("信任 & 技术素养", fontsize=13)
    ax3.legend(fontsize=9)
    ax3.grid(alpha=0.3)
    ax3.set_ylim(-0.05, 1.05)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  已保存: {save_path}")
    plt.close()


# ============================================================
# 2. 双参数热力图
# ============================================================

def sweep_two_params(p1_name, p1_vals, p2_name, p2_vals,
                     p1_payoff=False, p2_payoff=False, n_seeds=2):
    """双参数交叉扫描"""
    results = np.zeros((len(p1_vals), len(p2_vals)))

    for i, v1 in enumerate(p1_vals):
        for j, v2 in enumerate(p2_vals):
            overrides = {}
            payoff_overrides = {}
            if p1_payoff:
                payoff_overrides[p1_name] = v1
            else:
                overrides[p1_name] = v1
            if p2_payoff:
                payoff_overrides[p2_name] = v2
            else:
                overrides[p2_name] = v2

            cfg = make_config(overrides, payoff_overrides)
            vals = []
            for seed in range(n_seeds):
                r = run_single(cfg, seed=seed + 42)
                # 用品牌克制AI占比作为"健康指标"
                vals.append(r["brand_restrained"] + r["brand_human"])
            results[i, j] = np.mean(vals)

    return results


def plot_heatmap(p1_name, p1_vals, p2_name, p2_vals, results,
                 p1_label, p2_label, save_path=None):
    """绘制双参数热力图"""
    fig, ax = plt.subplots(figsize=(10, 8))

    im = ax.imshow(results, cmap='RdYlGn', aspect='auto',
                   origin='lower', vmin=0, vmax=1)

    ax.set_xticks(range(len(p2_vals)))
    ax.set_xticklabels([f"{v:.2f}" if isinstance(v, float) else str(v)
                        for v in p2_vals], rotation=45, fontsize=9)
    ax.set_yticks(range(len(p1_vals)))
    ax.set_yticklabels([f"{v:.2f}" if isinstance(v, float) else str(v)
                        for v in p1_vals], fontsize=9)

    ax.set_xlabel(p2_label, fontsize=13)
    ax.set_ylabel(p1_label, fontsize=13)
    ax.set_title(f"均衡健康度热力图\n(克制AI + 人类主导 占比)", fontsize=14, fontweight='bold')

    # 在每个格子标注数值
    for i in range(len(p1_vals)):
        for j in range(len(p2_vals)):
            val = results[i, j]
            color = 'white' if val < 0.4 or val > 0.8 else 'black'
            ax.text(j, i, f"{val:.2f}", ha='center', va='center',
                    fontsize=8, color=color)

    plt.colorbar(im, ax=ax, label='克制+人类主导 占比 (越绿越健康)')
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  已保存: {save_path}")
    plt.close()


# ============================================================
# 3. 蒙特卡洛统计
# ============================================================

def monte_carlo_analysis(n_samples=50):
    """随机采样参数空间，统计均衡类型分布"""
    equilibria = {"trust_rebuild": 0, "arms_race": 0, "restrained": 0, "mixed": 0}
    all_results = []

    for i in range(n_samples):
        cfg = make_config(
            overrides={
                "mutation_rate": random.uniform(0.005, 0.05),
                "imitation_strength": random.uniform(0.05, 0.3),
                "tech_diffusion_rate": random.uniform(0.01, 0.1),
                "trust_decay": random.uniform(0.005, 0.05),
                "tech_boost": random.uniform(0.05, 0.3),
            },
            payoff_overrides={
                "high_return": random.uniform(6, 15),
                "trust_premium": random.uniform(1, 8),
                "privacy_loss": random.uniform(-10, -2),
            }
        )

        r = run_single(cfg, seed=i + 100)
        all_results.append(r)

        # 分类均衡
        if r["brand_human"] > 0.4:
            equilibria["trust_rebuild"] += 1
        elif r["brand_aggressive"] > 0.4 and r["consumer_counter"] + r["consumer_block"] > 0.5:
            equilibria["arms_race"] += 1
        elif r["brand_restrained"] > 0.4:
            equilibria["restrained"] += 1
        else:
            equilibria["mixed"] += 1

    return equilibria, all_results


def plot_monte_carlo(equilibria, all_results, save_path=None):
    """绘制蒙特卡洛分析结果"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("蒙特卡洛敏感性分析", fontsize=16, fontweight='bold')

    # 图1: 均衡类型分布饼图
    ax1 = axes[0]
    labels = ['信任重建', '军备竞赛', '克制均衡', '混合均衡']
    sizes = [equilibria["trust_rebuild"], equilibria["arms_race"],
             equilibria["restrained"], equilibria["mixed"]]
    colors_pie = ['#27ae60', '#e74c3c', '#f39c12', '#95a5a6']
    explode = [0.05] * 4

    wedges, texts, autotexts = ax1.pie(sizes, explode=explode, labels=labels,
                                        colors=colors_pie, autopct='%1.0f%%',
                                        shadow=True, startangle=90,
                                        textprops={'fontsize': 11})
    for t in autotexts:
        t.set_fontsize(12)
        t.set_fontweight('bold')
    ax1.set_title(f"均衡类型分布 (N={sum(sizes)})", fontsize=13)

    # 图2: 品牌策略 vs 信任 散点图
    ax2 = axes[1]
    trusts = [r["trust"] for r in all_results]
    aggressive = [r["brand_aggressive"] for r in all_results]
    restrained = [r["brand_restrained"] for r in all_results]

    sc = ax2.scatter(aggressive, trusts, c=restrained, cmap='RdYlGn',
                     s=60, alpha=0.7, edgecolors='gray', linewidth=0.5)
    ax2.set_xlabel("激进AI占比", fontsize=12)
    ax2.set_ylabel("信任水平", fontsize=12)
    ax2.set_title("参数空间探索: 激进AI vs 信任", fontsize=13)
    plt.colorbar(sc, ax=ax2, label='克制AI占比')
    ax2.grid(alpha=0.3)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  已保存: {save_path}")
    plt.close()


# ============================================================
# 主入口
# ============================================================

def run_sensitivity_analysis(output_dir="."):
    """运行完整敏感性分析"""
    import os

    print("=" * 60)
    print("       AI营销演化博弈 —— 敏感性分析")
    print("=" * 60)

    # ---- 1. 单参数扫描 ----
    print("\n[1/3] 单参数扫描...")

    sweeps = [
        ("tech_diffusion_rate", np.arange(0.0, 0.12, 0.015).tolist(), False, "技术扩散速率"),
        ("mutation_rate", np.arange(0.0, 0.08, 0.01).tolist(), False, "突变率"),
        ("imitation_strength", np.arange(0.02, 0.35, 0.04).tolist(), False, "模仿强度"),
        ("trust_premium", [0, 1, 2, 3, 4, 5, 6, 8, 10], True, "信任溢价"),
        ("privacy_loss", [-10, -8, -6, -4, -2, 0], True, "隐私损失"),
        ("high_return", [4, 6, 8, 10, 12, 15, 20], True, "激进AI高回报"),
    ]

    for param, vals, is_payoff, label in sweeps:
        print(f"  扫描: {label} ({param})")
        results = sweep_single_param(param, vals, is_payoff, n_seeds=3)
        plot_single_sweep(param, vals, results, label,
                         save_path=os.path.join(output_dir, f"sweep_{param}.png"))

    # ---- 2. 双参数热力图 ----
    print("\n[2/3] 双参数交叉分析...")

    print("  热力图: 技术扩散 × 信任溢价")
    p1_vals = np.arange(0.0, 0.1, 0.02).tolist()
    p2_vals = [0, 1, 2, 4, 6, 8]
    hm = sweep_two_params("tech_diffusion_rate", p1_vals,
                          "trust_premium", p2_vals,
                          p1_payoff=False, p2_payoff=True, n_seeds=2)
    plot_heatmap("tech_diffusion_rate", p1_vals,
                 "trust_premium", p2_vals, hm,
                 "技术扩散速率", "信任溢价",
                 save_path=os.path.join(output_dir, "heatmap_diffusion_trust.png"))

    print("  热力图: 激进AI回报 × 隐私损失")
    p1_vals = [4, 6, 8, 10, 12, 15]
    p2_vals = [-10, -8, -6, -4, -2, 0]
    hm2 = sweep_two_params("high_return", p1_vals,
                           "privacy_loss", p2_vals,
                           p1_payoff=True, p2_payoff=True, n_seeds=2)
    plot_heatmap("high_return", p1_vals,
                 "privacy_loss", p2_vals, hm2,
                 "激进AI回报", "隐私损失感知",
                 save_path=os.path.join(output_dir, "heatmap_return_privacy.png"))

    # ---- 3. 蒙特卡洛分析 ----
    print("\n[3/3] 蒙特卡洛分析 (50次采样)...")
    equilibria, all_results = monte_carlo_analysis(n_samples=50)
    plot_monte_carlo(equilibria, all_results,
                     save_path=os.path.join(output_dir, "monte_carlo.png"))

    # ---- 打印汇总 ----
    print("\n" + "=" * 60)
    print("  敏感性分析完成！")
    print("=" * 60)
    print(f"\n【蒙特卡洛均衡分布 (N=50)】")
    total = sum(equilibria.values())
    print(f"  信任重建: {equilibria['trust_rebuild']}/{total} ({equilibria['trust_rebuild']/total:.0%})")
    print(f"  军备竞赛: {equilibria['arms_race']}/{total} ({equilibria['arms_race']/total:.0%})")
    print(f"  克制均衡: {equilibria['restrained']}/{total} ({equilibria['restrained']/total:.0%})")
    print(f"  混合均衡: {equilibria['mixed']}/{total} ({equilibria['mixed']/total:.0%})")

    print(f"\n  生成图表 {6 + 2 + 1} 张，保存在: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    import os
    output_dir = os.path.dirname(os.path.abspath(__file__))
    run_sensitivity_analysis(output_dir)
