import duckdb

con = duckdb.connect()
for t in ["orders_clean", "stores", "experiment_assignment", "cost_rider_by_hour"]:
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{t}.csv')")

con.execute("""CREATE VIEW o AS
SELECT *, hour(created_ist) AS hr,
 CASE WHEN hour(created_ist) < 4 THEN 'night' ELSE 'day' END AS period
FROM orders_clean WHERE created_ist >= TIMESTAMP '2026-09-28'""")

# 56 nights: 28 Sep se 22 Nov 2026 (week 9-16)
con.execute("""CREATE VIEW cm AS
WITH x AS (
 SELECT o.city, o.period, count(*) n,
  sum(0.22*(gmv-discount) + delivery_fee - r.rider_cost_per_order - 7) m
 FROM o LEFT JOIN cost_rider_by_hour r ON o.hr = r.hour
 GROUP BY ALL),
s AS (
 SELECT city, count(*)*56*2300 AS cost FROM stores
 WHERE lower(night_enabled::VARCHAR) IN ('true','1','yes','y')
 GROUP BY city)
SELECT x.city, period, n,
 m - CASE WHEN period='night' THEN coalesce(s.cost,0) ELSE 0 END AS total
FROM x LEFT JOIN s USING (city)""")

q = {
"Q1": "SELECT count(*) FROM orders_clean",
"Q2": "SELECT city, round(sum(gmv-refund_gmv),2) net_gmv FROM o GROUP BY city ORDER BY 2 DESC",
"Q3": "SELECT round(100.0*avg((period='night')::INT),2) night_pct FROM o",
"Q4": "SELECT period, round(avg(gmv),2) aov FROM o GROUP BY period",
"Q5": "SELECT period, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) on_time_pct FROM o GROUP BY period",
"Q6": "SELECT period, round(sum(total)/sum(n),2) cm_per_order FROM cm GROUP BY period",
"Q7": "SELECT city, round(total/n,2) cm_per_night_order FROM cm WHERE period='night' ORDER BY 2 LIMIT 1",
"Q8": """SELECT round(100.0*avg((n>=2)::INT),2) repeat_pct FROM
 (SELECT customer_id, count(*) n FROM o WHERE period='night' GROUP BY 1)""",
"Q9": "SELECT period, round(100*sum(refund_gmv)/sum(gmv),2) refund_pct FROM o GROUP BY period",
"Q10": """SELECT sum(c-1) duplicates FROM
 (SELECT order_id, gmv<0 neg, count(*) c FROM read_csv_auto('orders.csv') GROUP BY 1,2)""",
"Q11": """SELECT count(*) utc_rows FROM read_csv('orders.csv', all_varchar=true)
 WHERE regexp_matches(trim(created_at), '(Z|\\+00:00)$')""",
"Q12": """WITH a AS (SELECT DISTINCT customer_id, experiment_group g FROM experiment_assignment),
 n AS (SELECT customer_id, count(*) c FROM o WHERE period='night' GROUP BY 1),
 t AS (SELECT g, avg(coalesce(c,0)) per_user FROM a LEFT JOIN n USING (customer_id) GROUP BY g)
 SELECT g, round(per_user,4) per_user,
  round(100*(per_user/(SELECT per_user FROM t WHERE lower(g)='control')-1),2) lift_pct FROM t""",
}

with open("answers.md", "w", encoding="utf-8") as f:
    for name, sql in q.items():
        result = con.execute(sql).df().to_string(index=False)
        print(f"\n{name}\n{result}")
        f.write(f"## {name}\n```sql\n{sql}\n```\n```\n{result}\n```\n")