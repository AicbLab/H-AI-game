"""
AI营销演化博弈模型 —— 品牌 vs 消费者 的智能军备竞赛
基于智能体的演化博弈建模 (Agent-Based Evolutionary Game)

核心场景：品牌用AI做营销 ↔ 消费者用AI反制营销
参考文献：《澎湃新闻》"用魔法打败魔法"报道
"""

import random
import math
import numpy as np
from enum import IntEnum
from collections import defaultdict


# ============================================================
# 1. 策略枚举
# ============================================================

class BrandStrategy(IntEnum):
    AGGRESSIVE_AI = 0   # 激进AI营销：高投入、高触达、高风险
    RESTRAINED_AI = 1   # 克制AI营销：适度使用AI，保留人类判断
    HUMAN_LED = 2       # 人类主导营销：主动声明不用AI，打信任牌


class ConsumerStrategy(IntEnum):
    PASSIVE = 0         # 被动接受：不做任何反制
    AI_COUNTER = 1      # AI反制：用AI识别AI内容、反向干扰
    ACTIVE_BLOCK = 2    # 主动屏蔽：使用工具彻底屏蔽广告


# ============================================================
# 2. 收益矩阵
# ============================================================

class PayoffMatrix:
    """
    非对称博弈收益矩阵
    返回 (brand_payoff, consumer_payoff)
    """

    def __init__(self, params=None):
        p = params or {}

        # 品牌收益参数
        self.high_return = p.get("high_return", 10)        # 激进AI对被动消费者
        self.mid_return = p.get("mid_return", 5)           # 中等收益
        self.low_return = p.get("low_return", 2)           # 人类主导的稳定低收益
        self.zero_return = p.get("zero_return", 0)         # 被屏蔽

        # 消费者收益/成本参数
        self.trust_premium = p.get("trust_premium", 4)     # 信任溢价
        self.privacy_loss = p.get("privacy_loss", -6)      # 被过度洞察的隐私损失
        self.counter_satisfaction = p.get("counter_satisfaction", 3)  # 反制成功的满足感
        self.block_cost = p.get("block_cost", -1)          # 屏蔽工具的使用成本
        self.ai_counter_cost = p.get("ai_counter_cost", -2)  # AI反制的学习成本

    def get_payoff(self, brand_s: BrandStrategy, consumer_s: ConsumerStrategy):
        """根据策略组合返回双方收益"""
        matrix = {
            # (品牌策略, 消费者策略): (品牌收益, 消费者收益)
            (BrandStrategy.AGGRESSIVE_AI, ConsumerStrategy.PASSIVE):
                (self.high_return, self.privacy_loss),
            (BrandStrategy.AGGRESSIVE_AI, ConsumerStrategy.AI_COUNTER):
                (self.mid_return * 0.5, self.counter_satisfaction + self.ai_counter_cost),
            (BrandStrategy.AGGRESSIVE_AI, ConsumerStrategy.ACTIVE_BLOCK):
                (self.zero_return, self.block_cost),

            (BrandStrategy.RESTRAINED_AI, ConsumerStrategy.PASSIVE):
                (self.mid_return, 0),
            (BrandStrategy.RESTRAINED_AI, ConsumerStrategy.AI_COUNTER):
                (self.mid_return * 0.8, self.counter_satisfaction * 0.5),
            (BrandStrategy.RESTRAINED_AI, ConsumerStrategy.ACTIVE_BLOCK):
                (self.low_return, self.block_cost),

            (BrandStrategy.HUMAN_LED, ConsumerStrategy.PASSIVE):
                (self.low_return, self.trust_premium),
            (BrandStrategy.HUMAN_LED, ConsumerStrategy.AI_COUNTER):
                (self.low_return * 1.2, self.trust_premium),
            (BrandStrategy.HUMAN_LED, ConsumerStrategy.ACTIVE_BLOCK):
                (self.low_return * 0.8, self.trust_premium * 0.5),
        }
        return matrix[(brand_s, consumer_s)]


# ============================================================
# 3. 智能体定义
# ============================================================

class BrandAgent:
    def __init__(self, agent_id, strategy=None, tech_budget=None):
        self.id = agent_id
        self.strategy = strategy if strategy is not None else random.choice(list(BrandStrategy))
        self.tech_budget = tech_budget or random.uniform(0.3, 1.0)
        self.trust_capital = 0.5       # 品牌信任资本 [0, 1]
        self.cumulative_payoff = 0.0
        self.round_payoff = 0.0
        self.history = []              # 策略历史

    def record(self):
        self.history.append(self.strategy)


class ConsumerAgent:
    def __init__(self, agent_id, strategy=None, tech_literacy=None):
        self.id = agent_id
        self.strategy = strategy if strategy is not None else ConsumerStrategy.PASSIVE
        self.tech_literacy = tech_literacy or random.uniform(0.0, 0.5)
        self.trust_threshold = random.uniform(0.3, 0.7)  # 信任崩塌阈值
        self.cumulative_payoff = 0.0
        self.round_payoff = 0.0
        self.neighbors = []            # 社会网络邻居
        self.history = []

    def record(self):
        self.history.append(self.strategy)


# ============================================================
# 4. 社会网络生成 (小世界网络)
# ============================================================

def build_small_world_network(agents, k=4, beta=0.3):
    """
    Watts-Strogatz 小世界网络
    k: 每个节点的近邻数
    beta: 重连概率
    """
    n = len(agents)
    # 环形近邻
    for i in range(n):
        for j in range(1, k // 2 + 1):
            neighbor = agents[(i + j) % n]
            if neighbor not in agents[i].neighbors:
                agents[i].neighbors.append(neighbor)
                neighbor.neighbors.append(agents[i])

    # 随机重连
    for i in range(n):
        for j in range(1, k // 2 + 1):
            if random.random() < beta:
                old_neighbor = agents[(i + j) % n]
                # 随机选一个非邻居、非自身的节点
                candidates = [a for a in agents if a != agents[i] and a not in agents[i].neighbors]
                if candidates:
                    new_neighbor = random.choice(candidates)
                    if old_neighbor in agents[i].neighbors:
                        agents[i].neighbors.remove(old_neighbor)
                        old_neighbor.neighbors.remove(agents[i])
                    agents[i].neighbors.append(new_neighbor)
                    new_neighbor.neighbors.append(agents[i])


# ============================================================
# 5. 演化博弈模型
# ============================================================

class EvolutionaryGameModel:
    def __init__(self, config=None):
        cfg = config or {}

        # 规模参数
        self.n_brands = cfg.get("n_brands", 30)
        self.n_consumers = cfg.get("n_consumers", 200)
        self.n_rounds = cfg.get("n_rounds", 300)

        # 演化参数
        self.mutation_rate = cfg.get("mutation_rate", 0.02)     # 随机突变率
        self.imitation_strength = cfg.get("imitation_strength", 0.1)  # 模仿强度
        self.tech_diffusion_rate = cfg.get("tech_diffusion_rate", 0.05)  # 技术扩散速率
        self.trust_decay = cfg.get("trust_decay", 0.02)        # 信任自然衰减

        # 外部冲击：反制技术突破（降低消费者反制成本）
        self.tech_breakthrough_rounds = cfg.get("tech_breakthrough_rounds", [80, 160])
        self.tech_boost = cfg.get("tech_boost", 0.15)

        # 收益矩阵
        self.payoff_matrix = PayoffMatrix(cfg.get("payoff_params", {}))

        # 初始化智能体
        self._init_agents(cfg)

        # 构建消费者社会网络
        build_small_world_network(self.consumers, k=cfg.get("network_k", 6), beta=0.3)

        # 数据记录
        self.data = {
            "brand_strategy_dist": [],       # 品牌策略分布
            "consumer_strategy_dist": [],    # 消费者策略分布
            "avg_trust": [],                 # 平均信任水平
            "avg_tech_literacy": [],         # 平均技术素养
            "avg_brand_payoff": [],          # 品牌平均收益
            "avg_consumer_payoff": [],       # 消费者平均收益
        }

    def _init_agents(self, cfg):
        """初始化品牌和消费者群体"""
        # 品牌：初始以激进AI为主
        init_brand_dist = cfg.get("init_brand_dist", [0.6, 0.3, 0.1])
        self.brands = []
        for i in range(self.n_brands):
            r = random.random()
            if r < init_brand_dist[0]:
                s = BrandStrategy.AGGRESSIVE_AI
            elif r < init_brand_dist[0] + init_brand_dist[1]:
                s = BrandStrategy.RESTRAINED_AI
            else:
                s = BrandStrategy.HUMAN_LED
            self.brands.append(BrandAgent(i, strategy=s))

        # 消费者：初始以被动为主
        init_consumer_dist = cfg.get("init_consumer_dist", [0.8, 0.15, 0.05])
        self.consumers = []
        for i in range(self.n_consumers):
            r = random.random()
            if r < init_consumer_dist[0]:
                s = ConsumerStrategy.PASSIVE
            elif r < init_consumer_dist[0] + init_consumer_dist[1]:
                s = ConsumerStrategy.AI_COUNTER
            else:
                s = ConsumerStrategy.ACTIVE_BLOCK
            self.consumers.append(ConsumerAgent(i, strategy=s))

    def _play_round(self):
        """一轮博弈：随机配对品牌与消费者"""
        # 重置本轮收益
        for b in self.brands:
            b.round_payoff = 0.0
        for c in self.consumers:
            c.round_payoff = 0.0

        # 每个消费者随机遇到一个品牌
        for consumer in self.consumers:
            brand = random.choice(self.brands)
            bp, cp = self.payoff_matrix.get_payoff(brand.strategy, consumer.strategy)

            # 信任资本调节品牌收益
            bp *= (0.5 + 0.5 * brand.trust_capital)

            brand.round_payoff += bp
            consumer.round_payoff += cp
            brand.cumulative_payoff += bp
            consumer.cumulative_payoff += cp

    def _update_trust(self):
        """更新品牌信任资本"""
        for brand in self.brands:
            if brand.strategy == BrandStrategy.AGGRESSIVE_AI:
                # 激进AI -> 信任持续下降
                brand.trust_capital -= 0.03
            elif brand.strategy == BrandStrategy.RESTRAINED_AI:
                # 克制AI -> 信任缓慢恢复
                brand.trust_capital += 0.01
            else:
                # 人类主导 -> 信任显著恢复
                brand.trust_capital += 0.03

            # 自然衰减
            brand.trust_capital -= self.trust_decay * 0.5
            brand.trust_capital = max(0.0, min(1.0, brand.trust_capital))

    def _diffuse_tech_literacy(self):
        """消费者之间的技术素养扩散（社会学习）"""
        for consumer in self.consumers:
            if not consumer.neighbors:
                continue
            # 计算邻居中使用AI反制的比例
            counter_ratio = sum(
                1 for n in consumer.neighbors
                if n.strategy in (ConsumerStrategy.AI_COUNTER, ConsumerStrategy.ACTIVE_BLOCK)
            ) / len(consumer.neighbors)

            # 社会影响：邻居反制比例越高，自身技术素养提升越快
            consumer.tech_literacy += self.tech_diffusion_rate * counter_ratio
            consumer.tech_literacy = min(1.0, consumer.tech_literacy)

    def _evolve_strategies(self, round_num):
        """策略演化：模仿动态 + 突变"""
        # ---- 品牌策略演化 ----
        brand_payoffs = {b.id: b.round_payoff for b in self.brands}
        for brand in self.brands:
            # 随机选一个对手比较
            other = random.choice(self.brands)
            if other.id == brand.id:
                continue

            payoff_diff = other.round_payoff - brand.round_payoff
            # Fermi函数：切换概率
            prob = 1 / (1 + math.exp(-self.imitation_strength * payoff_diff))
            if random.random() < prob * 0.3:  # 品牌切换策略较保守
                brand.strategy = other.strategy

            # 突变
            if random.random() < self.mutation_rate:
                brand.strategy = random.choice(list(BrandStrategy))

        # ---- 消费者策略演化 ----
        for consumer in self.consumers:
            # 从邻居中模仿
            if consumer.neighbors:
                best_neighbor = max(consumer.neighbors, key=lambda n: n.round_payoff)
                payoff_diff = best_neighbor.round_payoff - consumer.round_payoff
                prob = 1 / (1 + math.exp(-self.imitation_strength * payoff_diff))
                if random.random() < prob * 0.5:
                    # 技术素养门槛：只有素养足够高才能采用AI反制
                    target_s = best_neighbor.strategy
                    if target_s == ConsumerStrategy.AI_COUNTER and consumer.tech_literacy < 0.3:
                        pass  # 素养不够，无法模仿
                    elif target_s == ConsumerStrategy.ACTIVE_BLOCK and consumer.tech_literacy < 0.2:
                        pass
                    else:
                        consumer.strategy = target_s

            # 信任崩塌触发：如果周围品牌激进AI太多，主动升级防御
            aggressive_exposure = sum(
                1 for b in random.sample(self.brands, min(5, len(self.brands)))
                if b.strategy == BrandStrategy.AGGRESSIVE_AI
            ) / min(5, len(self.brands))

            if aggressive_exposure > consumer.trust_threshold and consumer.tech_literacy > 0.25:
                if consumer.strategy == ConsumerStrategy.PASSIVE:
                    consumer.strategy = ConsumerStrategy.AI_COUNTER

            # 突变
            if random.random() < self.mutation_rate:
                consumer.strategy = random.choice(list(ConsumerStrategy))

    def _apply_tech_breakthrough(self, round_num):
        """外部冲击：反制技术突破"""
        if round_num in self.tech_breakthrough_rounds:
            for consumer in self.consumers:
                consumer.tech_literacy += self.tech_boost
                consumer.tech_literacy = min(1.0, consumer.tech_literacy)

    def _record_data(self):
        """记录本轮数据"""
        # 品牌策略分布
        brand_dist = [0, 0, 0]
        for b in self.brands:
            brand_dist[b.strategy] += 1
        brand_dist = [x / self.n_brands for x in brand_dist]
        self.data["brand_strategy_dist"].append(brand_dist)

        # 消费者策略分布
        consumer_dist = [0, 0, 0]
        for c in self.consumers:
            consumer_dist[c.strategy] += 1
        consumer_dist = [x / self.n_consumers for x in consumer_dist]
        self.data["consumer_strategy_dist"].append(consumer_dist)

        # 平均信任
        avg_trust = np.mean([b.trust_capital for b in self.brands])
        self.data["avg_trust"].append(avg_trust)

        # 平均技术素养
        avg_lit = np.mean([c.tech_literacy for c in self.consumers])
        self.data["avg_tech_literacy"].append(avg_lit)

        # 平均收益
        self.data["avg_brand_payoff"].append(np.mean([b.round_payoff for b in self.brands]))
        self.data["avg_consumer_payoff"].append(np.mean([c.round_payoff for c in self.consumers]))

    def run(self, verbose=True):
        """运行完整模拟"""
        for r in range(self.n_rounds):
            # 记录策略
            for b in self.brands:
                b.record()
            for c in self.consumers:
                c.record()

            # 博弈
            self._play_round()

            # 更新信任
            self._update_trust()

            # 技术扩散
            self._diffuse_tech_literacy()

            # 外部冲击
            self._apply_tech_breakthrough(r)

            # 策略演化
            self._evolve_strategies(r)

            # 记录数据
            self._record_data()

            if verbose and (r + 1) % 50 == 0:
                bd = self.data["brand_strategy_dist"][-1]
                cd = self.data["consumer_strategy_dist"][-1]
                print(f"[Round {r+1:3d}] "
                      f"品牌(激进:{bd[0]:.2f} 克制:{bd[1]:.2f} 人类:{bd[2]:.2f}) | "
                      f"消费者(被动:{cd[0]:.2f} 反制:{cd[1]:.2f} 屏蔽:{cd[2]:.2f}) | "
                      f"信任:{self.data['avg_trust'][-1]:.3f}")

        return self.data
