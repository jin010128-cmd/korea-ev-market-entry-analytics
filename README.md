# Korea EV Market Entry & Business Analytics

**Independent, public-source market-entry and operating analysis for a hypothetical overseas battery-electric passenger-car manufacturer.**  
A reproducible portfolio research project, not affiliated with an automaker, government agency or distributor.

[中文项目报告](韩国新能源汽车市场进入与商业经营分析.html) · [中文方法说明](docs/methodology_cn.md) · [面试讲解与追问](docs/interview_cn.md)

## Business question

If an overseas EV entrant were evaluating Korea for 2027, **is there a defensible opportunity to pilot a compact family electric SUV?** What customer segment, price band, channel footprint and unit economics would need to be validated before expanding?

## Evidence and findings

Snapshot: **2026-12-29**. National all-vehicle registrations from NABO/MOLIT cover 2021–2026 H1; KAIDA's member imported passenger-car registrations cover Jan 2025–Nov 2026, including one *derived* December 2025 month.

| Result | Scope | Interpretation |
|---|---|---|
| 221,025 BEV registrations in 2025; +50.4% YoY | National all vehicle types | Electrification is material; this is not the imported passenger-car addressable market |
| 165,868 imported BEV passenger registrations, Jan–Nov 2026 vs 84,045 a year earlier; +97.4% | KAIDA member scope, same period | Import BEV growth is strong; market mix is changing |
| 48.2% vs 30.1% BEV share | BEV / all KAIDA member imported passenger registrations, Jan–Nov | +18.1 percentage points; not foreign-brand share of national BEVs |
| +81,823 BEV registrations | Exact two-factor arithmetic bridge | Volume effect +25,515; mix effect +56,308. Not a causal model |
| 7 trim-level price/range references | Korean OEM product pages | Candidate 38.9–40.9 million KRW MSRP and 350–400 km certified range band for testing, not an engineered product |
| 49.8% Seoul + Gyeonggi | Jan–Nov 2026 KAIDA private-owner registrations, all fuel types | Regional channel demand proxy, not BEV-only end-user demand |

The independent external KAIDA × ConsumerInsight survey (4,866 unique participants) informs customer hypotheses. It is *not* original primary research and stated intentions are not purchase probabilities.

## Commercial entry model (all inputs are illustrative)

Imported passenger BEV **observable market pool** (not the entire national TAM) is annualized from Jan–Nov 2026: 165,868 × 12/11 ≈ 180,947. Forecast scenarios for 2027 vary growth, target-segment share and achievable share independently, then constrain deliveries by sales-channel capacity.

Revenue uses an agency-like **retail principal** simplification: (MSRP − brand discount) / (1 + 10% VAT). Consumer subsidy is not extra manufacturer revenue. Landed cost is an assumed all-in cost including relevant import charges, net of recoverable VAT; do not infer an actual tariff or contract. If the entrant instead sells wholesale to a dealer, rebuild pricing and channel cost under that contract to avoid double counting.

| Scenario | Annual deliveries | Operating contribution (bn KRW) | Break-even volume |
|---|---:|---:|---:|
| Downside | 390 | -2.73 | 2,667 |
| Base | 1,313 | 2.99 | 708 |
| Upside | 2,640 | 16.73 | 530 |

Base: 39.9 million KRW MSRP, 0.8 million discount, 26.2 million landed cost, 2.7 million channel, 0.9 million warranty, 0.8 million variable fees, 3.5 billion fixed launch spend. Contribution per unit = 4.95 million KRW; the break-even maximum landed cost at fixed 1,313 units is 28.48 million KRW.

Operating contribution is **not** audited operating profit, cash flow, EBITDA or an NPV. Financing, tax, capex, depreciation, duties validation and full working capital are excluded. A 45-day inventory funding proxy is reported separately; it is not a cash forecast.

Recommendation: **conditional pilot only**. Validate market segment volumes, product certification / subsidy eligibility, real buyer conversion and local service/landed cost before committing to expansion.

## Operating performance case

The report also includes a deliberately **synthetic 2027 budget-versus-execution dataset**, not company results. It models lead → test drive → order → delivery, channel capacity, inventory roll-forward and per-unit operating economics. The annual simulated volume is 1,257 vs 1,313 budgeted; operating contribution is 2.036 vs 2.993 bn KRW. The exact contribution variance bridge isolates volume (-0.277 bn), net price (-0.164 bn), variable cost (-0.401 bn) and fixed spend (-0.115 bn).

## Reproduce

Python 3.10+ (standard library only), no downloads, API credentials or package installation.

```bash
python src/run.py
python -m unittest discover -s tests -v
```

Open the generated HTML file locally in a browser; interactive scenario calculator is self-contained. The core pipeline includes **18 SQL/Python checks**, with **13 additional integrity checks** for 2025, channel evidence and the simulated operating model. Outputs refresh deterministically.

To alter inputs: edit `data/scenarios.csv` or `data/operating_case_assumptions.csv`. The operating case is reconciled to the **published Base scenario** and requires updating its plan if the base volume or fixed cost is changed; the report calculator supports independent ad hoc inputs without changing the operating case.

## Repository

```text
data/          Source-identified public aggregates, trim evidence, assumptions
src/           Python calculations, SQL audits, HTML report builder
outputs/       Generated KPI / forecast / bridge / scenario / sensitivity CSVs and JSON
docs/          Chinese methodology, data dictionary, interview guide
tests/         Reproducibility and invariant tests
*.html         Offline analytical dashboard and scenario calculator
```

## Known limitations and source audit

- KAIDA excludes non-member/grey imports and commercial vehicles, while national figures include all vehicle types. Do not combine denominators. Brand-level figures span all powertrains.
- In February 2025 KAIDA's displacement paragraph says 3,727 BEVs but its fuel table says 3,757; 3,757 reconciles all fuel categories to 20,199 registrations, so it is used. December 2025 is annual total less Jan–Nov, not an independent reported fuel observation.
- Forecast comparison uses eight common rolling holdouts (Apr–Nov 2026), one-step-ahead based only on information prior to each month. No robust seasonal inference; the transparent annualized baseline is retained rather than selecting a model on eight points.
- The model's target-segment share and obtainable share are assumptions, not market-share estimates from model-level sales. Market-entry validation requires price-band × model × region registrations and actual retail experiments.
- Public trim prices may change and are not necessarily transaction prices; model-year, options, certified Korean combined range, local tax/fee treatment and subsidy eligibility should be confirmed. Two battery capacity fields are intentionally unknown.
- Official 2026 price coefficients and announced 2027 prospective changes are screens, not final model-level grant calculations. Verify 2027 rules before entry.
- Consumer survey responses have distinct denominators; not population-level conversion. The Seoul/Gyeonggi proxy is for private legal owners, not every actual customer.
- The operating dataset is synthetic, stylized, same-month funnel; no causal claims about real sales or marketing. Real operations require cohort linkage, cancellations and multi-month delivery lags.
- All public facts have row-level source IDs; data are manually curated factual aggregates, not the full paid KAIDA database. See `data/sources.csv` and the original sources. Verify source terms before further redistribution.
- No customer-level personal data, internal financial information or employer-specific recruiting framing.

## 中文摘要

本项目贯穿“问：确定是否进入韩国市场的决策目标 → 拆：行业趋势、客群、竞品、合规、渠道和收入成本 → 算：市场增长分解、销量情景、单车贡献、盈亏平衡、预算偏差 → 说：条件性试点和下一步验证”。它把韩文资料研究、统计口径、Python/SQL、商业经营与跨国 GTM 结合起来，而不是仅展示模型数量。
