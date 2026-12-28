-- One row per check. A nonzero failures column is a failing integrity check.
SELECT 'national_unique_period' AS check_name, count(*)-count(DISTINCT period) AS failures FROM national
UNION ALL SELECT 'national_all_partition', count(*) FROM national WHERE all_new != domestic_all + imported_all
UNION ALL SELECT 'national_bev_partition', count(*) FROM national WHERE bev_new != domestic_bev + imported_bev
UNION ALL SELECT 'national_bev_subset', count(*) FROM national WHERE bev_new > all_new OR domestic_bev > domestic_all OR imported_bev > imported_all OR bev_new < 0
UNION ALL SELECT 'monthly_unique_period', count(*)-count(DISTINCT month) FROM monthly
UNION ALL SELECT 'monthly_fuel_partition', count(*) FROM monthly WHERE total != bev+hybrid+gasoline+diesel
UNION ALL SELECT 'monthly_owner_partition', count(*) FROM monthly WHERE total != private+business
UNION ALL SELECT 'monthly_selected_brand_subset', count(*) FROM monthly WHERE tesla+byd+zeekr>total OR tesla<0 OR byd<0 OR zeekr<0
UNION ALL SELECT 'monthly_region_subset', count(*) FROM monthly WHERE gyeonggi_private+seoul_private>private
UNION ALL SELECT 'monthly_nonnegative', count(*) FROM monthly WHERE total<=0 OR bev<0 OR hybrid<0 OR gasoline<0 OR diesel<0 OR private<0 OR business<0 OR gyeonggi_private<0 OR seoul_private<0
UNION ALL SELECT 'monthly_reported_ytd', CASE WHEN (SELECT SUM(total) FROM monthly)=(SELECT total FROM reference WHERE period='2026-YTD11') THEN 0 ELSE 1 END
UNION ALL SELECT 'prior_reported_ytd', CASE WHEN (SELECT SUM(prior_year_total) FROM monthly)=(SELECT total FROM reference WHERE period='2025-YTD11') THEN 0 ELSE 1 END
UNION ALL SELECT 'national_source_fk', count(*) FROM national n LEFT JOIN sources s ON n.source_id=s.id WHERE s.id IS NULL
UNION ALL SELECT 'monthly_source_fk', count(*) FROM monthly m LEFT JOIN sources s ON m.source_id=s.id WHERE s.id IS NULL
UNION ALL SELECT 'benchmark_source_fk', count(*) FROM benchmarks b LEFT JOIN sources p ON b.price_source_id=p.id LEFT JOIN sources q ON b.spec_source_id=q.id WHERE p.id IS NULL OR q.id IS NULL
UNION ALL SELECT 'benchmark_positive_price', count(*) FROM benchmarks WHERE price_mkrw<=0 OR (range_km IS NOT NULL AND range_km<=0)
UNION ALL SELECT 'survey_source_fk', count(*) FROM customer c LEFT JOIN sources s ON c.source_id=s.id WHERE s.id IS NULL;
