# Adventure Gatekeeper

> **Can this family join that tour?** 3,637 real tours checked. Calling 95 operators settles half of the open questions.

Checks whether a travel group can join a tour before it pays, and lists which operators to call when the listing does not say.

**[Fly between the islands](https://harshpaswanpro.github.io/adventure-gatekeeper/)**: put your group in a hot-air balloon, visit 25 floating adventure islands, and see which gates open. Then try the gatekeeper's job yourself.

![A tour of the page](assets/tour.gif)

## The problem

A family books a zipline, travels to it, and learns at the gate that the child is too young. The rule existed, but nobody showed it to them, or the listing never gave one.

This project checks 3,637 real tours in 64 destinations against six example groups. It answers three questions a category team would ask:

1. Which groups can join which tours?
2. Which listings leave the answer out, and which of those should be fixed first?
3. Which ten tours should be featured so that every group finds something?

## What it found

| Group | Let in | Ask the operator | Turned away |
|---|---|---|---|
| Couple | 3,637 | 0 | 0 |
| Family with a 5-year-old | 1,198 | 1,114 | 1,325 |
| Family with a 10-year-old | 2,077 | 1,114 | 446 |
| Parent and two teenagers | 2,310 | 1,114 | 213 |
| Couple, one expecting | 2 | 1,297 | 2,338 |
| Friends, one at 115 kg | 2,298 | 1,103 | 236 |

- 2,438 listings leave at least one group without an answer. Calling the operators of just **95 listings** would settle half of that, weighted by reviews.
- Ten featured tours chosen for reach give 26 group and activity matches. The ten most reviewed give 20. Both lists follow the same quality rules, and 26 is the most possible.
- Families with a 5-year-old can surely do 5 of the featured activities, against 2 on the most-reviewed list.

![Who can join](assets/who_can_join.png)

![How many listings give a weight limit](assets/weight_limits.png)

**What did not work:** filling a missing weight limit with the usual one for that activity. It missed by 9 kg on a typical tour, no better than one limit for everything, and was too high 41% of the time. So a blank stays a question.

## What it does not show

- The six groups are made up and count equally. Real bookings would weight them differently.
- Reviews stand in for demand. The data has no prices, dates or bookings, so no extra sales are claimed.
- The file's links to its own source pages did not open on 24 December 2026, so I could not check a limit against its listing. Do not use this to decide whether an activity is safe for someone.
- 49 titles do not mention the activity they are filed under. They are counted, but never featured.

## How it works

1. **Check.** SQL stops the run if an id repeats, a rating is impossible, or kilograms and pounds disagree.
2. **Decide.** One firm no closes the gate. If nothing says no but something is missing, the answer is ask. A blank is never read as yes.
3. **Rank the calls.** Each listing scores its reviews times the number of groups left waiting.
4. **Choose what to feature.** Start with a good list, then swap tours while that helps another group. Rated 4.5 or more by at least 100 people, one per destination, two per activity.

A missing weight limit only matters for someone above 80 kg, the lowest limit stated anywhere, and only for the 13 activities where at least one tour in ten states a limit.

## Run it

```
pip install -e ".[dev]"
gatekeeper run                                      # check every tour, write reports, charts and page
gatekeeper group 35:78 33:62 5:18 --where bali      # check your own group, as age:weight
pytest
```

The second command prints:

```
let in: 48  ask first: 4  turned away: 129
  Bali Snorkeling Tour at Blue Lagoon Beach - All-Inclusive (bali, 3350 reviews)
  Private Bali Blue Lagoon Snorkeling with All-Inclusive Tour (bali, 631 reviews)
  Bali White Water Rafting with Easiest Access - No Steep Up (bali, 335 reviews)
  Bali ATV Ride, Best Quad Bike Adventures (bali, 306 reviews)
  All Inclusive : Bali Blue Lagoon Snorkeling with Lunch &Transfers (bali, 180 reviews)
```

Add `:expecting` for someone who is expecting, for example `30:66:expecting`.

With Docker: `docker build -t gatekeeper . && docker run --rm gatekeeper`

## What is here

| Path | What it is |
|---|---|
| `reports/call_list.xlsx` | The 95 listings to fix first, with the question to ask. Scores are formulas |
| `reports/handoff.md` | Results, limits and next steps for whoever takes this over |
| `reports/gate_results.csv` | The answer for every tour and group, with the reason |
| `docs/index.html` | The page, one file with no outside libraries |
| `src/gatekeeper/` | `source` reads the data, `gate` holds the rules, `study` counts and ranks, `site` builds the page |
| `config.yml` | The groups and every setting |
| `tests/` | 36 tests, run on every push |

## Data

[Global Commercial Excursion Physical Restrictions & Passenger Weight Limits Dataset](https://zenodo.org/records/23920221), TourLimits Safety Labs, CC BY 4.0. See [data/README.md](data/README.md).

The code is under the MIT licence.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
