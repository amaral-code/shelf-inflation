-- Retail sales by state and activity: revenue and volume side by side, with the implicit price.
create or replace table retail as
select
    D1C as state, D5C as activity, strptime(D3C, '%Y%m')::date as month,
    max(try_cast(V as double)) filter (D4C = '56733') as revenue,
    max(try_cast(V as double)) filter (D4C = '56734') as volume
from raw_pmc
group by all;

-- IPCA measured in the capital of the same state. The first two digits of the IBGE code are the state.
create or replace table local_prices as
with monthly as (
    select left(D1C, 2) as state, D4C as category, strptime(D3C, '%Y%m')::date as month, try_cast(V as double) as change
    from raw_ipca_local
    where D2C = '63'
)
select state, category, month, exp(sum(ln(1 + change / 100)) over (partition by state, category order by month)) as price_index
from monthly;
