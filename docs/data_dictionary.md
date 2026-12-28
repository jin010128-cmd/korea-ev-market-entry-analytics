# Data dictionary / 数据字典

All counts are vehicles or registration records, unless stated. KRW million is M₩, KRW billion is B₩.

| File | Grain | Nature / source |
|---|---|---|
| national_registrations.csv | period | national all-vehicle new registration counts, NABO/MOLIT; 2026-H1 only |
| import_monthly_2025.csv | month | KAIDA member imported passenger registrations; Jan–Nov reported, Dec derived from annual minus Jan–Nov |
| import_monthly.csv | month | Jan–Nov 2026 KAIDA member imported passenger new registrations |
| import_reference.csv | period | reference all-fuel and BEV totals; missing cells mean unavailable |
| product_benchmarks.csv | brand + model + trim | manufacturer prices and Korean certified combined range; no imputed unknown fields |
| customer_evidence.csv | survey metric | external KAIDA × ConsumerInsight survey results; different populations |
| channel_evidence.csv | brand + measure | OEM press release evidence, no full network inventory |
| sources.csv | id | exact original source URLs and scope |
| scenarios.csv | scenario | analyst-chosen hypothetical assumptions, never observed data |
| operating_case_assumptions.csv | month | synthetic 2027 operating scenario inputs, no customer or commercial records |

### Main fields
- `all_new`, `domestic_all`, `imported_all`, `bev_new`, `domestic_bev`, `imported_bev`: counts at national all-vehicle scope. `passenger_bev_import_share_pct`: reported passenger BEV subset ratio (%), not the same as imported_bev/BEV all types. 
- `total`, `bev`, `hybrid`, `gasoline`, `diesel`: total/member fuel categories, counts; hybrid as reported aggregated in monthly release. `tesla`, `byd`, `zeekr`: named-brand registrations across fuel types; 0 means not listed / zero in published member table, not proof of zero parallel imports. 
- `private`, `business`: registered legal owner types. `gyeonggi_private`, `seoul_private`: private registered owner's area totals, all imports. `prior_year_total`: same month prior year all-import total.
- `observation_type`: reported (fuel table); derived_residual (2025 Dec). `note`: reconciliation caveats.
- `price_mkrw`: advertised Korean-market list price in million KRW, tax-benefit conditions as stated, before purchase subsidy; `range_km`: Korean combined certified range; `battery_kwh`: battery capacity if verified.
- `source_id`, `price_source_id`, `spec_source_id`: join to sources.id. Data snapshot date in `as_of`; live prices may change. 
- `market_growth_2027`, `segment_fraction`, `attainable_share`: fractions (0.10=10%). `outlets`, `units_per_outlet_month`, `productive_months`: assumed sales capacity. 
- `msrp_mkrw`, `discount_mkrw`, `landed_cost_mkrw`, `channel_mkrw`, `warranty_mkrw`, `other_variable_mkrw`, `consumer_subsidy_mkrw`: monetary assumptions per vehicle. `fixed_launch_mkrw`: annual fixed operating spend proxy. 
- `planned_deliveries`, `planned_fixed_mkrw`, `lead_multiplier`, `testdrive_rate`, `order_rate`, `delivery_rate`, `receipts`, `actual_discount_mkrw`, `actual_landed_cost_mkrw`, `actual_fixed_mkrw`: simulated inputs. Outputs prefixed `actual_` are **synthetic** scenario execution, not observations.

### Generated outputs
- National/monthly KPI tables: reported counts plus calculated dimensions/ratios.
- `growth_bridge.csv`, `ytd_brand_bridge.csv`, `monthly_brand_bridge.csv`: exact arithmetic, effects not causal.
- `monthly_yoy.csv`, `ytd_comparison.csv`: same-period comparison.
- `forecast_backtest.csv` / `forecast_scores.csv`: initial 6-month (Jun–Nov 2026) comparison retained for reproducibility; `rolling_forecast_backtest.csv` / `rolling_forecast_scores.csv`: final five-method 8-month Apr–Nov 2026 comparison used in report.
- `entry_scenarios.csv`: supply/demand minimum, unit contribution, operating contribution, break-even volume, indicative subsidy-adjusted customer price, 45-day inventory funding proxy.
- `sensitivity_grid.csv` / `volume_channel_grid.csv`: independent partial sensitivities, no elasticity inference.
- `policy_price_screen.csv`: indicative price coefficients only, not binding subsidy determination.
- `operating_monthly_simulated.csv`, `operating_summary_simulated.csv`, `operating_variance_bridge_simulated.csv`: synthetic budget-versus-execution.
- `data_quality_checks.csv`: checks and failures; `analysis.json`: combined result backing dashboard.
