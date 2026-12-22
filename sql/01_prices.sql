-- Monthly IPCA for Brazil: one row per code and month, with the index rebuilt from the monthly changes.
-- The two source tables (2012-2019 and 2020 on) use the same codes; a code that starts later keeps its own start.
create or replace table prices as
with monthly as (
    select
        strptime(D3C, '%Y%m')::date as month,
        coalesce(nullif(regexp_extract(D4N, '^(\d+)\.', 1), ''), '0') as code,
        regexp_replace(D4N, '^\d+\.', '') as name,
        max(try_cast(V as double)) filter (D2C = '63') as change,
        max(try_cast(V as double)) filter (D2C = '66') as weight
    from raw_ipca_br
    group by all
)
select
    month, code, name, change, weight,
    exp(sum(ln(1 + change / 100)) over (partition by code order by month)) as price_index
from monthly
where change is not null;

-- Price relative to the general index: above 1 means the item got more expensive than the basket.
create or replace view relative_prices as
select p.*, p.price_index / g.price_index as relative
from prices p
join prices g on g.month = p.month and g.code = '0';
