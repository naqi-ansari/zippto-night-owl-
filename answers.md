## Q1
```sql
SELECT count(*) FROM orders_clean
```
```
 count_star()
       316981
```
## Q2
```sql
SELECT city, round(sum(gmv-refund_gmv),2) net_gmv FROM o GROUP BY city ORDER BY 2 DESC
```
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
## Q3
```sql
SELECT round(100.0*avg((period='night')::INT),2) night_pct FROM o
```
```
 night_pct
     16.89
```
## Q4
```sql
SELECT period, round(avg(gmv),2) aov FROM o GROUP BY period
```
```
period    aov
 night 475.08
   day 575.30
```
## Q5
```sql
SELECT period, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) on_time_pct FROM o GROUP BY period
```
```
period  on_time_pct
 night        80.31
   day        66.58
```
## Q6
```sql
SELECT period, round(sum(total)/sum(n),2) cm_per_order FROM cm GROUP BY period
```
```
period  cm_per_order
   day         97.17
 night        -21.52
```
## Q7
```sql
SELECT city, round(total/n,2) cm_per_night_order FROM cm WHERE period='night' ORDER BY 2 LIMIT 1
```
```
     city  cm_per_night_order
Hyderabad              -52.14
```
## Q8
```sql
SELECT round(100.0*avg((n>=2)::INT),2) repeat_pct FROM
 (SELECT customer_id, count(*) n FROM o WHERE period='night' GROUP BY 1)
```
```
 repeat_pct
      85.72
```
## Q9
```sql
SELECT period, round(100*sum(refund_gmv)/sum(gmv),2) refund_pct FROM o GROUP BY period
```
```
period  refund_pct
 night        2.72
   day        1.81
```
## Q10
```sql
SELECT sum(c-1) duplicates FROM
 (SELECT order_id, gmv<0 neg, count(*) c FROM read_csv_auto('orders.csv') GROUP BY 1,2)
```
```
 duplicates
     3702.0
```
## Q11
```sql
SELECT count(*) utc_rows FROM read_csv('orders.csv', all_varchar=true)
 WHERE regexp_matches(trim(created_at), '(Z|\+00:00)$')
```
```
 utc_rows
   102224
```
## Q12
```sql
WITH a AS (SELECT DISTINCT customer_id, experiment_group g FROM experiment_assignment),
 n AS (SELECT customer_id, count(*) c FROM o WHERE period='night' GROUP BY 1),
 t AS (SELECT g, avg(coalesce(c,0)) per_user FROM a LEFT JOIN n USING (customer_id) GROUP BY g)
 SELECT g, round(per_user,4) per_user,
  round(100*(per_user/(SELECT per_user FROM t WHERE lower(g)='control')-1),2) lift_pct FROM t
```
```
            g  per_user  lift_pct
free_delivery    0.7467     14.85
      control    0.6501      0.00
```
