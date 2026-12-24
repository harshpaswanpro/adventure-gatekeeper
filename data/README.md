# Data

`tours.csv` is `tourlimits_restrictions_dataset_2026.csv` from [Zenodo record 23920221](https://zenodo.org/records/23920221), published by TourLimits Safety Labs on 3 November 2026 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The file is unchanged, only renamed. MD5: `1606d120366978b1e825ed5b2ae43464`.

It lists 3,637 tours with minimum age, weight limit, whether someone expecting can join, rating and reviews.

When it is read:

- A minimum age of 0 (1,113 tours) is treated as "not stated", not as "all ages".
- One minimum age of 70 is treated as a mistake, so "not stated".
- Extra spaces in titles are removed.
- Blank ratings and reviews (171 tours) are kept as "no reviews yet".

The links in the file's last column gave "page not found" when I tried them on 24 December 2026.
