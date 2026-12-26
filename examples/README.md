# Scripts for Judge_Link.xlsx

One script exports the sheets to CSV. The other shows the joins the workbook was built for. Both need Python 3.8 or later and no packages, and neither changes the workbook. Run them from the top folder of this repository. On Windows, type `python` instead of `python3`.

## Export the sheets to CSV

```
python3 examples/export_sheets.py ../judge-link-csv
```

This writes one CSV file per sheet to the folder you name.

| In the workbook | In the CSV |
| --- | --- |
| Dates | `YYYY-MM-DD` |
| Ids and other numbers | The digits the workbook stores: `1377086`, not `1377086.0`. The workbook stores every id as a number, so there are no leading zeros to lose. |
| Text | Exactly as stored, including accents and the 90 `MiddleName` cells that hold a single space |
| Blank cells, rows and columns | Blank, and still in place. `DistrictJudges` has an empty fourth column with no name. The last `Enddate` in `SenateDates` is blank because that period has not ended. |

To see what changed between two releases, export both and compare the files. Add `--workbook OTHER_FILE.xlsx` to export a different workbook.

## Join the sheets to other databases

```
python3 examples/join_examples.py senate
python3 examples/join_examples.py scdb ../SCDB_2026_01_justiceCentered_Citation.csv ../joined.csv
python3 examples/join_examples.py songer ../cta96.csv ../songer-joined.csv
```

`senate` looks up each confirmation date in `SenateDates` and needs no other file. `scdb` and `carp-manning` read a file you download and write a new CSV with the judge's columns added to each row. `fjc` adds the FJC's confirmation and service dates to `CircuitJudges`, which has no dates. Keep downloads and joined files outside this repository, which does not redistribute source data.

`songer` writes one row per recorded judge position in each case. It skips blank codes and the values `0`, `9999` and `99999`. A case with all 15 positions skipped produces no rows. The Songer counts below refer to judge positions.

Each Songer row contains `casenum`, `year`, `marker` (position 1 to 15), `codej` (the code before recoding) and `jvote` (the vote for that position), followed by six columns from `CircuitJudges`. Other case fields are omitted.

| Example | File to download | Its column = workbook column | Rows matched |
| --- | --- | --- | --- |
| `scdb` | [Supreme Court Database](https://scdb.la.psu.edu/data/): Justice Centered Data, organized by Supreme Court Citation, CSV (unzip it) | `justiceName` = `justice Name` | 84,256 of 84,256 (2026 Release 01) |
| `songer` | [Songer Courts of Appeals Database](http://www.songerproject.org/us-courts-of-appeals-databases.html): original database, 1925–1996, saved as CSV (see below) | `codej1` to `codej15` = `ids` | 49,647 of 54,599 |
| `carp-manning` | [Carp–Manning U.S. District Court Database](https://www.umassd.edu/cas/polisci/resources/us-district-court-database/): Excel file, as downloaded | `judge` = `judge` | 108,798 of 110,977 |
| `fjc` | [FJC directory export](https://www.fjc.gov/history/judges/biographical-directory-article-iii-federal-judges-export): `federal-judicial-service.csv` | `nid` = `nid` | 1,073 of 1,073 |

Rows without a match stay in the result with the added columns blank. In Songer, nearly all unmatched positions come from cases before 1946 or district judges who sat on a circuit panel.

To save Songer's Stata file as CSV, run `use cta96_stata.dta` and then `export delimited using cta96.csv` in Stata. If a download link on the Songer page fails, change `http:` to `https:` in its address.

### If you write your own join

- **SCDB: join on the name.** For seven justices (Black, Reed, Frankfurter, Douglas, Murphy, Jackson and Burton), `justicenum` is not the number SCDB uses in `justice`. A join on the number gives them another justice's `nid` and confirmation date, with no error message.
- **Songer: some judges have two codes.** The example applies the recodes in Songer's documentation when looking up each judge. Without them, 1,249 rows find no match, mostly Eleventh Circuit judges.
- **Songer: check the years.** About 1% of the matched rows (493) fall outside the judge's time on the bench, because some codes in that file mark the wrong judge. Compare `year` with the dates from the `fjc` example before you study one judge.
- **Songer: the example is for 1925–1996.** The 1997–2002 update names its judge columns `J1`, `J2` and so on, and gives some codes to other judges. Code 346 is Sarokin in the original list and Barry in the update.
- **Carp–Manning: the [2013–2019 extension](https://github.com/financeprofessormckee/District-Court-Database) joins the same way.** Its `cm_judge` is `judge` here, and its `fjc_nid` is `nid`.
- **`nid` can repeat.** Eleven appear twice in `CircuitJudges` and eleven appear twice in `DistrictJudges`, so a join that starts from `nid` can return two rows for one judge.
