# Canadian RESP & 20% CESG Education Savings Planner (`canadian-resp-cesg-education-planner`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency** Canadian family education-savings optimizer enforcing CRA's **$50,000 lifetime RESP limit**, **20% CESG federal grant** ($500/yr, $1,000/yr catch-up, **$7,200 lifetime cap**), comparing Annual Pacing vs Hybrid Front-Loading vs Lump Sum, and connecting to local **LM Studio (`http://localhost:1234/v1`)** for private family planning briefs.  
> 零依赖加拿大教育储蓄计划（**RESP**）与联邦 20% 补贴（**CESG**，上限 $7,200）优化器：对比按年定投、首年大额+定投混合与一次性供款，并原生接入本地 **LM Studio** 生成家庭教育规划建议。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/canadian-resp-cesg-education-planner.git
cd canadian-resp-cesg-education-planner
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m canadian_resp --report docs/sample_resp_report.html
open docs/sample_resp_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
