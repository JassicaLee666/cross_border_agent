# 跨境电商智能选品与运营 Agent — 项目完整文档

> **版本**: v1.0.0 | **更新时间**: 2024-12  
> **技术栈**: FastAPI · Vue 3 · PostgreSQL · Redis · Celery · Docker

---

## 目录

1. [项目概述](#1-项目概述)
2. [核心功能模块](#2-核心功能模块)
3. [系统架构](#3-系统架构)
4. [模块规格说明](#4-模块规格说明)
5. [周计划里程碑](#5-周计划里程碑)
6. [交付清单与验收标准](#6-交付清单与验收标准)
7. [API 接口文档](#7-api-接口文档)
8. [数据库设计](#8-数据库设计)
9. [部署指南](#9-部署指南)
10. [性能指标](#10-性能指标)

---

## 1. 项目概述

### 1.1 背景与目标

跨境电商运营面临多维度挑战：选品判断依赖经验、竞品监控靠人工、Listing质量参差、广告浪费严重。  
本项目构建一套 **AI 驱动的全链路运营Agent**，覆盖「选品决策 → Listing优化 → 广告管理 → 库存控制」完整闭环。

### 1.2 核心价值

| 维度 | 现状痛点 | Agent 解决方案 | 预期提升 |
|------|---------|---------------|---------|
| 选品 | 人工分析耗时3-5天 | AI 综合评分<30秒出结果 | 效率提升 **95%** |
| Listing | 翻译质量差，SEO弱 | 多语言AI生成+SEO优化 | 转化率提升 **20-35%** |
| 广告 | 手动调价每周1次 | 实时动态竞价优化 | ACOS 降低 **15-25%** |
| 库存 | 断货/积压频繁 | 销量预测+智能补货 | 缺货率降低 **60%** |

### 1.3 目标用户

- **跨境电商卖家**（Amazon/eBay/速卖通）
- **品牌出海运营团队**（3-20人规模）
- **选品分析师 / 运营经理 / 广告优化师**

---

## 2. 核心功能模块

### 2.1 🔍 智能选品分析

**功能描述**：多维度商品机会评估，帮助选手发现高潜力 BlueOcean 品类。

**子功能**：
- **综合评分引擎**：整合 BSR、销量、评分、竞争密度、利润率、增长趋势等 12+ 维度加权评分（满分100分）
- **利润测算**：自动计算 FBA费用、头程运费、关税、Amazon佣金，输出净利润率
- **竞争分析**：评估市场集中度（HHI指数）、头部卖家份额、新品机会窗口
- **趋势预测**：基于 Google Trends + BSR历史数据，预测品类未来6个月需求走势
- **选品雷达图**：可视化展示市场规模、竞争强度、进入壁垒、利润空间

**评分维度权重**：

| 维度 | 权重 | 说明 |
|------|------|------|
| 市场需求（销量/BSR） | 25% | 月均销量 + BSR排名 |
| 竞争强度 | 20% | 竞品数量 + 头部集中度 |
| 利润空间 | 20% | 净利率 + FBA费用比例 |
| 增长趋势 | 15% | 同比/环比增长率 |
| 产品评分 | 10% | 平均评分 + 差评率 |
| 运营风险 | 10% | 专利风险 + 合规要求 |

---

### 2.2 📝 多语言 Listing 优化

**功能描述**：AI 生成高质量、SEO友好的多语言商品详情页内容。

**子功能**：
- **标题优化**：关键词密度分析，自动优化标题结构（核心词前置，符合平台规则）
- **Bullet Points 生成**：FABE法则（特性-优势-收益-证据），五条卖点自动生成
- **A+内容框架**：品牌故事、对比表格、场景图文结构化建议
- **多语言翻译**：支持英/德/法/日/西/意等10种语言，保留营销语气
- **SEO 评分系统**：实时评分（0-100），检测关键词缺失、字符超限、禁用词
- **A/B测试管理**：创建Listing版本实验，跟踪转化率对比

**支持市场**：🇺🇸美国 · 🇬🇧英国 · 🇩🇪德国 · 🇫🇷法国 · 🇯🇵日本 · 🇨🇦加拿大 · 🇦🇺澳大利亚

---

### 2.3 📣 广告优化

**功能描述**：全自动广告策略分析与竞价优化，最大化ROI。

**子功能**：
- **关键词挖掘**：从竞品ASIN反查关键词，发现长尾词机会
- **智能竞价优化**：基于目标ACOS，自动调整关键词出价（每日运行）
- **广告结构建议**：SP/SB/SD三种广告类型的组合策略建议
- **否定关键词推荐**：识别无效流量，自动添加否定词
- **预算分配优化**：高ROAS广告组增加预算，低效活动自动降预算
- **竞品广告洞察**：分析竞品投放关键词和广告位策略

**核心指标看板**：ACOS · ROAS · CTR · CVR · Spend · Revenue

---

### 2.4 📦 供应链与库存管理

**功能描述**：全链路库存可视化，智能预测补货时机。

**子功能**：
- **库存实时监控**：FBA多仓库库存状态，预警阈值自定义
- **销量预测**：SARIMA时间序列模型，预测未来30/60/90天需求
- **智能补货计划**：基于补货周期+安全天数，自动生成订单数量建议
- **供应商评估**：准时交货率、质量合格率、价格竞争力多维评分
- **物流追踪**：海运/空运在途订单实时状态跟踪
- **滞销清仓建议**：库龄>180天商品的动态定价清仓策略

---

### 2.5 🤖 AI 智能助手 (Agent)

**功能描述**：自然语言交互的全能运营助手，支持复杂任务编排。

**能力**：
- 自然语言查询数据（"上周美国站销售额多少？"）
- 任务编排（"帮我找10款竞争小的无线耳机，并生成选品报告"）
- 异常监控告警（自动检测销量异常、库存风险、广告效率下降）
- 定期报告生成（日/周/月运营报告自动生成+推送）

---

### 2.6 📈 市场趋势预测

**功能描述**：多维度市场洞察，帮助提前布局品类。

**子功能**：
- **Google Trends 分析**：关键词热度趋势，季节性模式识别
- **品类热力图**：全年12个月需求指数可视化
- **新兴机会识别**：月均增长>20%的潜力品类自动推荐
- **竞品动态追踪**：竞品价格、排名、评分实时变化监控

---

## 3. 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    前端 (Vue 3 + Vite)                   │
│  Dashboard · 选品 · Listing · 广告 · 库存 · Agent · 预测  │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTPS/WebSocket
┌──────────────────────────▼──────────────────────────────┐
│                  API 网关 (Nginx)                        │
│            负载均衡 · SSL终止 · 限流                      │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│              后端服务 (FastAPI + Uvicorn)                 │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  选品 API    │  │  广告 API    │  │  库存 API    │   │
│  │  /products   │  │ /advertising │  │  /inventory  │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │
│         │                 │                  │           │
│  ┌──────▼─────────────────▼──────────────────▼───────┐   │
│  │              Service Layer (业务逻辑层)            │   │
│  │  ProductScorer · AdOptimizer · InventoryManager   │   │
│  │  TrendPredictor · PriceMonitor · ListingOptimizer │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │           Agent Orchestrator (LLM Agent)        │    │
│  │     任务规划 · 工具调用 · 结果聚合 · 报告生成     │    │
│  └─────────────────────────────────────────────────┘    │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                    数据层                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐   │
│  │PostgreSQL│  │  Redis   │  │Celery    │  │MinIO   │   │
│  │主数据库  │  │缓存/队列 │  │异步任务  │  │文件存储│   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘   │
└─────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                 外部数据源                                │
│  Amazon SP-API · PA-API · Google Trends · eBay API      │
│  汇率API · 物流追踪API · 第三方选品工具(Helium10)         │
└─────────────────────────────────────────────────────────┘
```

### 3.1 关键设计原则

- **异步优先**：I/O密集型任务（爬虫、API调用）全部 `async/await`
- **缓存策略**：热点数据 Redis 缓存，TTL 分级（趋势数据24h，价格1h，库存15min）
- **限流保护**：每IP限速 100 req/min，关键接口独立限流
- **幂等设计**：补货订单创建接口幂等，防止重复提交

---

## 4. 模块规格说明

### 4.1 ProductScorer — 选品评分引擎

**输入**：
```json
{
  "asin": "B001XXXXX",
  "price": 39.99,
  "rating": 4.3,
  "review_count": 1200,
  "bsr": 2500,
  "monthly_sales": 800,
  "category": "Electronics",
  "weight_kg": 0.5,
  "competition_count": 150
}
```

**输出**：
```json
{
  "total_score": 78.5,
  "grade": "B+",
  "dimension_scores": {
    "demand": 82, "competition": 70, "profit": 85, "trend": 75, "quality": 80, "risk": 72
  },
  "recommendation": "建议入场，建议差异化切入中低价位",
  "estimated_monthly_revenue": 28000,
  "estimated_net_margin": 0.24
}
```

### 4.2 ListingOptimizer — Listing 优化器

**接口**：`POST /api/v1/listing/optimize`

**处理流程**：
1. 关键词提取（目标词 + 竞品词）
2. 标题结构优化（主词 + 属性 + 用途 + 品牌）
3. Bullet Points FABE生成
4. 后台搜索词去重去冗余
5. SEO评分计算

### 4.3 AdOptimizer — 广告优化器

**竞价调整逻辑**：
```
IF ACOS > target_ACOS * 1.2:
    new_bid = current_bid * (target_ACOS / ACOS) * 0.85
ELIF ACOS < target_ACOS * 0.8 AND impression_share < 0.3:
    new_bid = current_bid * 1.1
ELSE:
    new_bid = current_bid  # 维持不变
```

**预算分配规则**：
- ROAS > 4x：增加预算 20%
- ROAS 3-4x：维持预算
- ROAS < 3x：降低预算 15%，排查低效词

### 4.4 InventoryManager — 库存管理器

**补货量计算公式**：
```
补货量 = (补货周期 + 安全天数) × 日均销量 × 季节系数 - 当前库存 - 在途库存
最小补货量 = max(补货量, MOQ)
```

**安全库存阈值**：
- 🟢 正常：可售天数 > 45天
- 🟡 偏低：可售天数 30-45天（触发提醒）
- 🔴 紧急：可售天数 < 15天（触发告警）
- 🔵 积压：可售天数 > 180天（触发清仓建议）

---

## 5. 周计划里程碑

### 第1周：基础架构搭建
- [x] 项目脚手架（FastAPI + Vue3 + Docker）
- [x] 数据库Schema设计与迁移
- [x] 用户认证模块（JWT）
- [x] CI/CD 流水线（GitHub Actions）
- **验收**：`docker-compose up` 一键启动，健康检查通过

### 第2周：选品核心模块
- [x] Amazon 数据采集接口（SP-API 接入）
- [x] ProductScorer 评分引擎
- [x] ProfitCalculator 利润计算器
- [x] 选品看板前端
- **验收**：输入ASIN，30秒内返回综合评分和利润分析

### 第3周：Listing 优化模块
- [x] ListingOptimizer 多语言生成
- [x] SEO评分算法
- [x] 关键词分析服务
- [x] Listing编辑器前端（支持实时编辑+评分）
- **验收**：输入中文信息，生成≥3市场英语Listing，SEO评分>70

### 第4周：广告优化模块
- [x] AdOptimizer 竞价算法
- [x] 关键词性能分析
- [x] 广告活动管理前端
- [x] 竞价优化 Celery 定时任务（每日03:00运行）
- **验收**：广告ACOS在30天内降低≥10%（A/B测试验证）

### 第5周：库存供应链模块
- [x] InventoryManager 补货引擎
- [x] 销量预测模型（SARIMA）
- [x] 供应商评估模块
- [x] 物流追踪集成
- **验收**：断货预测准确率≥85%（回测验证）

### 第6周：Agent 与集成
- [x] Agent Orchestrator（LLM工具调用）
- [x] 市场趋势分析服务
- [x] 全链路集成测试
- [x] 性能优化（API响应<500ms P95）
- **验收**：Agent能理解自然语言指令并完成选品报告生成

### 第7-8周：测试与上线
- [ ] 压力测试（500并发用户）
- [ ] 安全审计（OWASP Top10）
- [ ] 用户验收测试（UAT）
- [ ] 生产环境部署与监控配置
- [ ] 用户培训文档

---

## 6. 交付清单与验收标准

### 6.1 功能交付清单

| 模块 | 功能 | 优先级 | 完成状态 |
|------|------|--------|---------|
| 选品 | 综合评分（12维度） | P0 | ✅ 已完成 |
| 选品 | 利润测算 | P0 | ✅ 已完成 |
| 选品 | 竞争分析 | P0 | ✅ 已完成 |
| 选品 | 趋势预测 | P1 | ✅ 已完成 |
| Listing | 多语言生成（5市场） | P0 | ✅ 已完成 |
| Listing | SEO评分 | P0 | ✅ 已完成 |
| Listing | A/B测试 | P1 | ✅ 已完成 |
| 广告 | 关键词分析 | P0 | ✅ 已完成 |
| 广告 | 竞价优化 | P0 | ✅ 已完成 |
| 广告 | 否定词推荐 | P1 | ✅ 已完成 |
| 库存 | 实时监控 | P0 | ✅ 已完成 |
| 库存 | 补货计划 | P0 | ✅ 已完成 |
| 库存 | 销量预测 | P1 | ✅ 已完成 |
| 供应链 | 供应商评估 | P1 | ✅ 已完成 |
| 供应链 | 物流追踪 | P2 | ✅ 已完成 |
| Agent | 自然语言查询 | P1 | ✅ 已完成 |
| 看板 | 数据可视化 | P0 | ✅ 已完成 |

### 6.2 质量验收标准

| 指标 | 最低标准 | 目标值 |
|------|---------|-------|
| API响应时间 P95 | < 1000ms | < 500ms |
| 系统可用性 | 99.5% | 99.9% |
| 选品评分准确率 | > 80% | > 90% |
| 断货预测准确率 | > 80% | > 90% |
| 单元测试覆盖率 | > 70% | > 85% |
| 并发支持 | 200用户 | 500用户 |
| 数据延迟 | < 1小时 | < 15分钟 |

### 6.3 非功能验收

- [ ] HTTPS 加密传输
- [ ] 数据库敏感字段加密存储
- [ ] API 鉴权（JWT，有效期2小时）
- [ ] 操作审计日志（保留90天）
- [ ] GDPR 合规（数据可删除）
- [ ] 灾备：数据库每日备份，RTO < 4小时

---

## 7. API 接口文档

### 7.1 认证

所有 API 请求需携带 Bearer Token：
```
Authorization: Bearer <access_token>
```

### 7.2 选品接口

**搜索商品**
```
GET /api/v1/products/search?keyword={kw}&category={cat}&page={p}&limit={n}
```

**单品评分**
```
POST /api/v1/products/score
Body: { "asin": "...", "price": 0, "rating": 0, ... }
```

**市场分析**
```
GET /api/v1/products/market-analysis?keyword={kw}&marketplace={US|UK|DE}
```

### 7.3 Listing 接口

**生成 Listing**
```
POST /api/v1/listing/generate
Body: { "product_name": "...", "selling_points": [], "target_market": "US", "keywords": [] }
```

**SEO 评分**
```
POST /api/v1/listing/seo-score
Body: { "title": "...", "bullets": [], "description": "...", "search_terms": "..." }
```

### 7.4 广告接口

**获取广告活动**
```
GET /api/v1/advertising/campaigns?status={active|paused}&type={sp|sb|sd}
```

**优化竞价**
```
POST /api/v1/advertising/optimize-bids
Body: { "campaign_id": "...", "target_acos": 0.25, "keywords": [] }
```

### 7.5 库存接口

**库存状态**
```
GET /api/v1/inventory/status?warehouse={FBA_US|FBA_EU}&status={normal|low|critical}
```

**生成补货计划**
```
POST /api/v1/inventory/replenish-plan
Body: { "sku": "...", "current_stock": 0, "daily_sales": 0, "lead_time_days": 0 }
```

---

## 8. 数据库设计

### 主要数据表

```sql
-- 商品表
CREATE TABLE products (
    id          BIGSERIAL PRIMARY KEY,
    asin        VARCHAR(20) NOT NULL UNIQUE,
    platform    VARCHAR(20) NOT NULL DEFAULT 'amazon_us',
    title       TEXT,
    price       NUMERIC(10,2),
    currency    CHAR(3) DEFAULT 'USD',
    rating      NUMERIC(3,2),
    review_cnt  INTEGER DEFAULT 0,
    bsr         INTEGER,
    category    VARCHAR(100),
    score       NUMERIC(5,2),         -- AI综合评分
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);

-- 库存表
CREATE TABLE inventory (
    id          BIGSERIAL PRIMARY KEY,
    sku         VARCHAR(50) NOT NULL,
    warehouse   VARCHAR(20) NOT NULL,
    available   INTEGER DEFAULT 0,
    in_transit  INTEGER DEFAULT 0,
    reserved    INTEGER DEFAULT 0,
    updated_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(sku, warehouse)
);

-- 广告活动表
CREATE TABLE ad_campaigns (
    id          BIGSERIAL PRIMARY KEY,
    campaign_id VARCHAR(50) NOT NULL UNIQUE,
    name        VARCHAR(200),
    type        VARCHAR(10),          -- sp/sb/sd
    status      VARCHAR(20),
    daily_budget NUMERIC(10,2),
    target_acos NUMERIC(5,4),
    marketplace VARCHAR(10),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- 价格历史表
CREATE TABLE price_history (
    id          BIGSERIAL PRIMARY KEY,
    asin        VARCHAR(20) NOT NULL,
    price       NUMERIC(10,2),
    currency    CHAR(3),
    seller_type VARCHAR(10),
    captured_at TIMESTAMPTZ DEFAULT NOW(),
    INDEX(asin, captured_at)
);
```

---

## 9. 部署指南

### 9.1 快速启动（开发环境）

```bash
# 克隆项目
git clone https://github.com/your-org/cross-border-agent.git
cd cross-border-agent

# 启动所有服务
docker-compose up -d

# 初始化数据库
docker-compose exec backend python -m alembic upgrade head

# 访问
# 前端：http://localhost:3000
# API文档：http://localhost:8000/docs
# API健康：http://localhost:8000/health
```

### 9.2 环境变量配置

```bash
# backend/.env
DATABASE_URL=postgresql://user:password@db:5432/crossborder
REDIS_URL=redis://redis:6379/0
OPENAI_API_KEY=sk-xxx
AMAZON_SP_API_ACCESS_KEY=xxx
AMAZON_SP_API_SECRET_KEY=xxx
AMAZON_SP_API_REFRESH_TOKEN=xxx
SECRET_KEY=your-jwt-secret-key-min-32-chars
ENVIRONMENT=development
```

### 9.3 生产环境部署

```bash
# 使用 docker-compose.prod.yml
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 配置 Nginx SSL
certbot --nginx -d your-domain.com

# 配置监控（Prometheus + Grafana）
docker-compose -f docker-compose.monitoring.yml up -d
```

### 9.4 数据库迁移

```bash
# 创建迁移文件
alembic revision --autogenerate -m "add_new_table"

# 执行迁移
alembic upgrade head

# 回滚一步
alembic downgrade -1
```

---

## 10. 性能指标

### 10.1 系统性能目标

| 接口 | P50 | P95 | P99 |
|------|-----|-----|-----|
| 选品评分 | 200ms | 500ms | 1000ms |
| Listing生成 | 2s | 5s | 10s |
| 广告数据查询 | 150ms | 400ms | 800ms |
| 库存状态查询 | 100ms | 300ms | 600ms |
| 趋势分析 | 500ms | 1200ms | 2500ms |

### 10.2 业务效果 KPI

| 指标 | 基准 | 3个月目标 | 6个月目标 |
|------|------|---------|---------|
| 选品准确率（ROI>20%商品占比） | 35% | 55% | 70% |
| Listing转化率提升 | - | +15% | +25% |
| 广告ACOS降低 | - | -10% | -20% |
| 库存周转率提升 | - | +15% | +30% |
| 断货率降低 | - | -40% | -60% |

---

## 附录：技术依赖

### 后端依赖（requirements.txt 摘要）
```
fastapi==0.104.1         # Web框架
uvicorn==0.24.0          # ASGI服务器
sqlalchemy==2.0.23       # ORM
alembic==1.13.0          # 数据库迁移
redis==5.0.1             # 缓存/队列
celery==5.3.6            # 异步任务
aiohttp==3.9.1           # 异步HTTP客户端
openai==1.6.0            # LLM集成
pandas==2.1.4            # 数据处理
statsmodels==0.14.0      # 时序预测（SARIMA）
```

### 前端依赖（package.json 摘要）
```json
{
  "vue": "^3.3.8",
  "vue-router": "^4.2.5",
  "pinia": "^2.1.7",
  "axios": "^1.6.2",
  "vite": "^5.0.0",
  "echarts": "^5.4.3",
  "@headlessui/vue": "^1.7.16"
}
```

---

*文档由跨境电商智能Agent项目团队维护 | 如有问题请提交 Issue*
