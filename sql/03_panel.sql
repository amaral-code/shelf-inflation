-- Twelve-month changes in logs: volume sold and local price relative to local inflation.
-- Twelve months remove the season. The join on the month, not on the row number, keeps gaps as gaps.
create or replace table panel as
with base as (
    select s.segment, r.state, r.month, ln(r.volume) as volume, ln(p.price_index / g.price_index) as relative, ln(r.revenue / r.volume) as deflator
    from retail r
    join segments s using (activity)
    join local_prices p on p.state = r.state and p.month = r.month and p.category = s.category
    join local_prices g on g.state = r.state and g.month = r.month and g.category = '7169'
    where r.volume > 0
)
select
    a.segment, a.state, a.month,
    a.volume - b.volume as volume,
    a.relative - b.relative as price,
    a.deflator - b.deflator as deflator,
    f.relative - a.relative as future_price
from base a
join base b on b.segment = a.segment and b.state = a.state and b.month = a.month - interval 12 month
left join base f on f.segment = a.segment and f.state = a.state and f.month = a.month + interval 12 month;
