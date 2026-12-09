<div align="center">

# Silas Ferreira Tomé
**Sports Scientist & High Performance Data Analyst** · *MSc in High Performance Training (FMH-ULisboa)*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/silastome)
[![Email](https://img.shields.io/badge/Email-10B981?style=flat-square&logo=gmail&logoColor=white)](mailto:silastome@outlook.com)
[![Research](https://img.shields.io/badge/MSc_Thesis-FMH_ULisboa-1E293B?style=flat-square)](#scientific-glossary--equations)

</div>

---

### Interactive Dual-Mode Football Performance Lab

> Built upon peer-reviewed methodologies applied across elite European football (*Williams et al., 2017; Martín-García et al., 2018; Impellizzeri et al., 2021; Mendiguchia et al., 2020; Opar et al., 2015*) — operationalizing continuous **EWMA (7:28)**, individualized **$P_{95}$ Relative Speed Exposure (RSEI)**, **Match-Day Specificity (%MD)**, and objective **Return-to-Play (RTP) Gating**.

<div align="center">
  <img src="./assets/football_lab.svg" alt="Dual-Mode Football Performance Lab" width="100%"/>
</div>

#### Test the Simulation Engine (Click any parameter to trigger live recalculation via GitHub Actions)

| **Left Panel: Microcycle & External Load Lab** | **Right Panel: Return-to-Play (RTP) Gatekeeper** |
| :--- | :--- |
| **1. Microcycle Phase (`MD` Reference)**<br>[`MD-4` (Acquisition)](https://github.com/silastome/silastome/issues/new?title=lab%3Aphase%3DMD-4&body=Click+Submit+new+issue+to+simulate+MD-4) · [`MD-3` (Match Replication)](https://github.com/silastome/silastome/issues/new?title=lab%3Aphase%3DMD-3&body=Click+Submit+new+issue+to+simulate+MD-3) · [`MD-2` (Speed Window)](https://github.com/silastome/silastome/issues/new?title=lab%3Aphase%3DMD-2&body=Click+Submit+new+issue+to+simulate+MD-2) · [`MD-1` (Tapering)](https://github.com/silastome/silastome/issues/new?title=lab%3Aphase%3DMD-1&body=Click+Submit+new+issue+to+simulate+MD-1) · [`MD+1` (Compensation)](https://github.com/silastome/silastome/issues/new?title=lab%3Aphase%3DMD%2B1&body=Click+Submit+new+issue+to+simulate+MD%2B1) | **1. Gate 1 — Eccentric Hamstring Asymmetry (NordBord)**<br>[`Optimal (<10%: 6.4%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Anordbord%3D6.4&body=Click+Submit+new+issue+to+simulate+NordBord+6.4%25) · [`Deficit (>10%: 14.2%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Anordbord%3D14.2&body=Click+Submit+new+issue+to+simulate+NordBord+14.2%25) |
| **2. Session Functional Profile ($K$-Means, $k=4$)**<br>[`C1` (Low)](https://github.com/silastome/silastome/issues/new?title=lab%3Acluster%3DC1&body=Click+Submit+new+issue+to+simulate+Cluster+C1) · [`C2` (Moderate)](https://github.com/silastome/silastome/issues/new?title=lab%3Acluster%3DC2&body=Click+Submit+new+issue+to+simulate+Cluster+C2) · [`C3` (High)](https://github.com/silastome/silastome/issues/new?title=lab%3Acluster%3DC3&body=Click+Submit+new+issue+to+simulate+Cluster+C3) · [`C4` (Very High)](https://github.com/silastome/silastome/issues/new?title=lab%3Acluster%3DC4&body=Click+Submit+new+issue+to+simulate+Cluster+C4) | **2. Gate 2 — Max Sprint Exposure (`%Vmáx P95`)**<br>[`Cleared (≥90%: 93.5%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Asprint%3D93.5&body=Click+Submit+new+issue+to+simulate+Sprint+93.5%25) · [`Sub-Threshold (<90%: 82.0%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Asprint%3D82.0&body=Click+Submit+new+issue+to+simulate+Sprint+82.0%25)<br>**3. Gate 3 — Chronic Load Baseline (`EWMA 28d`)**<br>[`Ready (≥85%: 91.0%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Achronic%3D91.0&body=Click+Submit+new+issue+to+simulate+Chronic+Load+91.0%25) · [`Deconditioned (<85%: 74.0%)`](https://github.com/silastome/silastome/issues/new?title=rtp%3Achronic%3D74.0&body=Click+Submit+new+issue+to+simulate+Chronic+Load+74.0%25) |

<details id="scientific-glossary--equations">
<summary><b>Scientific Glossary, Mathematical Formulations & Bibliographic Grounding (Click to expand)</b></summary>

<br>

#### 1. Left Panel Variables — Microcycle & External Load DSS (*Tomé, 2026 — FMH-ULisboa*)

| Variable | Symbol / Unit | Mathematical Formulation & Operational Thresholds | Scientific Reference |
| :--- | :--- | :--- | :--- |
| **PlayerLoad** | $PL$ ($	ext{u.a.}$)<br>$PL\cdot	ext{min}^{-1}$ | $PL = \sum_{t=0}^{n} rac{\sqrt{(a_{y(t+1)}-a_{y(t)})^2 + (a_{x(t+1)}-a_{x(t)})^2 + (a_{z(t+1)}-a_{z(t)})^2}}{100}$<br>Triaxial inertial mechanical load normalized by effective session duration ($	ext{MD}$ capped at $100	ext{ min}$). | Boyd et al. (2011); Barrett et al. (2014); Staunton et al. (2026) |
| **EWMA Acute & Chronic** | $	ext{EWMA}_{7d}$<br>$	ext{EWMA}_{28d}$ ($	ext{u.a.}$) | $	ext{EWMA}_t = PL_t \cdot \lambda + (1 - \lambda)\cdot 	ext{EWMA}_{t-1}$, with $\lambda = rac{2}{N+1}$<br>Continuous daily grid ($PL_t = 0$ on rest days): $\lambda_{7} = 0.250$, $\lambda_{28} = 0.069$. | Williams et al. (2017) |
| **Acute:Chronic Workload Ratio** | $	ext{ACWR}$ ($	ext{u.a.}$) | $	ext{ACWR}_t = rac{	ext{EWMA}_{	ext{acute}, t}}{	ext{EWMA}_{	ext{chronic}, t}}$<br>Descriptive zones: `<0.80` Undertraining · `0.80–1.30` Stable Reference · `1.31–1.50` Moderate Alert · `>1.50` Acute Spike. *Non-causal operational flag.* | Gabbett (2016); Lolli et al. (2019); Impellizzeri et al. (2021) |
| **Relative Speed Exposure Index** | $	ext{RSEI}$ ($	ext{u.a.}$) | $	ext{RSEI}_{i,t} = rac{V_{	ext{máx}, i, t}}{P_{95}(V_{	ext{máx}, i})}$<br>Session peak speed relative to individual historical $P_{95}$. Flags: `<0.85` Sub-exposure · `0.85–1.05` Habitual · `>1.05` Supramaximal. | Clemente et al. (2023); Silva et al. (2024); Mendiguchia et al. (2020) |
| **Match-Day Specificity** | $\%MD$ ($\%$) | $\%MD_{i,t} = \left(rac{	ext{Distance}\cdot	ext{min}^{-1}_{i,t}}{	ext{Median}(	ext{Distance}\cdot	ext{min}^{-1}_{MD})}ight) 	imes 100$<br>Locomotor density relative to team competitive median (`46.65 m/min`). | Martín-García et al. (2018); Riboli et al. (2020); Ravé et al. (2020) |
| **Weekly Monotony & Strain** | $	ext{Monotonia}$ ($	ext{u.a.}$)<br>$	ext{Strain}$ ($	ext{u.a.}$) | $	ext{Monotonia} = rac{\overline{x}_{PL,7d}}{s_{PL,7d}} \in [1.0, 5.0]$ (Operational threshold: `< 2.0 u.a.`)<br>$	ext{Strain} = \left(\sum_{d=1}^{7} PL_dight) 	imes 	ext{Monotonia}$ | Foster (1998) |
| **Session Clusters** | $C_1 \dots C_4$ | Unsupervised $K$-Means ($k=4$, z-score standardized on $PL$, $	ext{HSR}$, $	ext{Sprint}$):<br>`C1` Low (`161.2 u.a.`) · `C2` Moderate (`253.4 u.a.`) · `C3` High (`343.1 u.a.`) · `C4` Very High (`503.9 u.a.`). | Wing et al. (2025) |

#### 2. Right Panel Variables — Clinical Return-to-Play (RTP) Gatekeeper (*Apex Performance AMS*)

| Gate / Criterion | Variable & Unit | Blocking Threshold | Scientific Reference |
| :--- | :--- | :--- | :--- |
| **Gate 1: Eccentric Strength** | Bilateral NordBord Asymmetry ($\%$) | **Pass:** `< 10.0%` bilateral deficit<br>**Block:** `≥ 10.0%` residual eccentric asymmetry | Opar et al. (2015) |
| **Gate 2: High-Speed Exposure** | Peak Velocity Exposure ($\%V_{	ext{máx}} P_{95}$) | **Pass:** `≥ 90.0%` of individual $P_{95}$ in controlled field progression<br>**Block:** `< 90.0%` insufficient hamstring architectural stimulus | Mendiguchia et al. (2020) |
| **Gate 3: Chronic Load Tolerance** | Chronic Workload Baseline ($\%	ext{EWMA}_{28d}$) | **Pass:** `≥ 85.0%` of pre-injury chronic baseline<br>**Block:** `< 85.0%` elevated acute spike risk upon full reintegration | Ardern et al. (2016); Gabbett (2016) |

> **Epistemological Disclaimer:** All indicators operate strictly as descriptive cognitive Decision Support System (DSS) flags relative to historical baselines. They do not constitute autonomous clinical diagnoses or deterministic injury predictions (*Impellizzeri et al., 2021; Staunton et al., 2022*).

</details>

---

### Core Engineering & Sports Science Systems

| **Apex Performance AMS** | **Football External Load DSS (MSc Thesis Pipeline)** |
| :--- | :--- |
| Full-stack multi-tenant Athlete Management System integrating external GNSS/IMU load, internal wellness/sRPE, NordBord eccentric strength, and RTP clinical gating with cryptographic `SHA-256` audit passports. | Reproducible open-source Python ETL & statistical pipeline processing 10 Hz Catapult GNSS/IMU raw files (`N = 1,299` valid sessions, `99.0%` retention), implementing continuous `EWMA`, `rmcorr`, Friedman/Wilcoxon tests, and `K-Means` clustering. |

---

<div align="center">
  <img src="https://github-readme-stats.vercel.app/api?username=silastome&show_icons=true&bg_color=0d1117&title_color=10b981&text_color=c9d1d9&icon_color=10b981&border_color=1e293b&hide_border=false" height="155" alt="GitHub Stats"/>
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=silastome&layout=compact&bg_color=0d1117&title_color=10b981&text_color=c9d1d9&border_color=1e293b&hide_border=false" height="155" alt="Top Languages"/>
</div>
