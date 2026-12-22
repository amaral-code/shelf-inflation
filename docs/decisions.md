# Decisions and limits

**Rebuild the index from monthly changes.** IBGE publishes the monthly change by item, with two decimals. Compounding them gives the 36-month change. For general inflation the result matches the official 12-month figure to the second decimal.

**Two tables, same codes.** The basket changed in January 2020. Items in both baskets are joined by code; items created in 2020 start there and are left out of comparisons that need an earlier date.

**"..." is missing, not zero.** IBGE writes three dots when an item was not surveyed. A test makes sure it never becomes a change of 0%.

**The IPCA is the price, not the survey's own deflator.** Retail sales come with revenue and volume, and dividing them gives a price. Using it would put the same error on both sides of the equation. The results keep that version (`survey_deflator`) to show the difference: it is closer to −1 in every segment.

**Twelve-month changes.** They remove the season and slow trends in taste. The cost is that consecutive months overlap, so errors are clustered by state, and the national series uses errors robust to 12 months of autocorrelation.

**Eleven states.** They are the ones with both surveys, except Santa Catarina, which has retail sales but no price survey. With 11 groups the interval uses the t distribution with 10 degrees of freedom.

**Leave out March 2020 to June 2022.** A 12-month change in that period compares a lockdown with normal months. The result with those months is published too.

**A season must survive new years.** The seasonal pattern measured up to November 2023 is compared with the monthly changes of the following 36 months. Only a correlation of 0.3 or more counts as "held up". Rice, personal care, coffee and most packaged goods fail.

## Not done

- **Cost of raw materials:** no attempt to say whether a price fell because of cost or competition.
- **DIEESE food basket:** optional in the plan; it repeats food prices that the IPCA already covers with more items.
