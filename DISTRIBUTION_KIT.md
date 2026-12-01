# Zero-Cost Backlink & Distribution Kit (`tool.purewearspace.com`)

> 所有文案均按**反硬广 / 纯工具与数据共享**标准撰写，直接复制提交即可。

---

## 1. GitHub 发布（1 分钟）
1. 登录 GitHub（账号 `wcy150817-ai`）→ 新建公开仓库 **`cleaning-ops-benchmarks`**（不要勾选 README/License，因为本地已生成）。
2. 在本机终端执行：
   ```bash
   cd /Users/bnoit/Documents/GitHub/cleaning-ops-benchmarks
   git push -u origin main
   ```
3. 推送后 GitHub Actions CI 会自动变绿，并对外展示指向 `https://tool.purewearspace.com/` 的全部开放工具链接。

---

## 2. Zenodo DOI 数据集发布（拿学术/高权引用凭证）
- 入口：`https://zenodo.org` → 用 GitHub 账号登录 → **GitHub Sync** 勾选 `cleaning-ops-benchmarks` → 在 GitHub 发一个 `v1.0.0` Release，Zenodo 自动签发永久 DOI！
- **Title**：`Commercial Cleaning Operations Benchmarks, Chemical Dilution Ratios & Dry Cleaner Valuation Reference Dataset (2026)`
- **Description**：Open MIT-licensed CSV tables and Python verification formulas covering commercial janitorial production rates (sq ft/hr), 1:4–1:256 chemical proportioning, OSHA HazCom incompatible-mix safety matrix, IRS Schedule C cleaning P&L benchmarks, and Main Street dry cleaner SDE valuation multiples. Companion interactive browser tools: https://tool.purewearspace.com/

---

## 3. SaaSHub & AlternativeTo 目录提交
- **提交地址**：`https://www.saashub.com/submit` & `https://alternativeto.net/manage-apps/`
- **Product Name**：`PureWear Cleaning Ops Calculators`
- **URL**：`https://tool.purewearspace.com/`
- **Tagline**：`30+ free, no-login calculators for commercial cleaning bids, chemical dilutions, OSHA labels, and Schedule C bookkeeping.`
- **Listed as Free Alternative to**：`CleanGuru`, `ZenMaid Profit Calculator`, `Omni Dilution Calculator`
- **Pricing**：`Free (No Login / Open Web Tools)`

---

## 4. Reddit 垂直社区精准答疑模板（`r/sweatystartup` / `r/EntrepreneurRideAlong` / `r/CleaningTips`）
> **规则**：只在真实求助帖（问“商业保洁怎么按平方英尺报价”“干洗店怎么估价”“1:64 喷壶加多少盎司”“清洁公司记账表格”）下方先直接给出具体数字答案，最后轻带一句工具链接，严禁发纯推广帖！

- **遇到问商业保洁报价/工时**：
  > Quick ballpark: unobstructed open office vacuuming usually runs ~5,500–7,500 sq ft/hr, routine cubicles ~3,000–3,500 sq ft/hr, and restrooms ~3.5 min per fixture. Don't forget to add ~20–25% payroll burden (FICA/SUTA/WC) on top of base wage before dividing by `(1 - target margin)`. If you want to test room-by-room hours without signing up for SaaS, I put the standard production rates and a free no-login calculator here: `https://tool.purewearspace.com/tools/time-estimator/` (raw CSV rates are also open on GitHub).
- **遇到问 1:64 / 1:128 稀释比例或漂白水混用安全**：
  > At 1:64 it's 2 fl oz per gallon (0.5 fl oz / 15 mL in a 32 oz spray bottle); at 1:128 it's 1 fl oz per gallon (0.25 fl oz in a 32 oz bottle). Always add cool water first and never mix bleach with ammonia or acid bowl cleaners. Here's a quick oz/mL lookup + printable OSHA bottle label tool if you need it for your crew: `https://tool.purewearspace.com/tools/mixing-guide/`
