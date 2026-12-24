# Handoff note

## The question

Can a travel group join the tour it is looking at, and if we cannot tell, whom do we ask first?

## The answer

Out of 3,637 tours:

| Group | Let in | Ask the operator | Turned away |
|---|---|---|---|
| Couple | 3,637 | 0 | 0 |
| Family with a 5-year-old | 1,198 | 1,114 | 1,325 |
| Family with a 10-year-old | 2,077 | 1,114 | 446 |
| Parent and two teenagers | 2,310 | 1,114 | 213 |
| Couple, one expecting | 2 | 1,297 | 2,338 |
| Friends, one at 115 kg | 2,298 | 1,103 | 236 |

- 2,438 listings leave at least one group without an answer. The first 95 on the call list hold half of the question, weighted by reviews.
- 9 destination and group pairs have almost nothing sure to take that group. The expecting couple has this problem everywhere.
- The featured ten give 26 group and activity matches. The ten most reviewed give 20. The most possible is 26.

## Do not guess a missing weight limit

I tested filling a blank with the usual limit for that activity, on 493 tours with a known limit. The typical miss was 9 kg, no better than using one limit for everything (9 kg). It was too high 41% of the time, which is the unsafe direction. So a blank stays a question.

## What to do next

1. Ask the operators on `call_list.xlsx`, in order.
2. Ask for age, weight and expecting on every new listing before it goes live.
3. Show the answer before payment, not in the small print.
4. Then measure cancellations and refunds before and after. This file has neither, so no saving is claimed.

## Limits

- The groups are made up and count equally. Change them in `config.yml` to match real bookings.
- Reviews stand in for demand. They are not bookings.
- The source file has no prices, dates or bookings.
- The file's own links to its source pages did not open on 24 December 2026, so no limit was checked against an operator. Never use this to decide whether an activity is safe for someone.
- 49 titles do not mention the activity they are filed under. They are kept in the counts and left out of the featured list.
- 1 minimum age was above any sensible value and is treated as missing.
- A separate minimum age for drivers is in the source but is not used.
