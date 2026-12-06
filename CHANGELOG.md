# Changelog

Corrections to `Judge_Link.xlsx`, newest first.

## 2026-12-05

Four Supreme Court justices had the Senate majority at confirmation coded backwards. Each
was confirmed by a Democratic Senate but was coded as confirmed by a Republican one.

| Sheet | Justice | Confirmed | Senate | Was | Now |
| --- | --- | --- | --- | --- | --- |
| SupremeCourtJustices | TCClark | 1949-08-18 | 81st Congress, Democratic 54-42 | Republican Senate = 1, Democrat Senate = 0 | Republican Senate = 0, Democrat Senate = 1 |
| SupremeCourtJustices | SMinton | 1949-10-04 | 81st Congress, Democratic 54-42 | Republican Senate = 1, Democrat Senate = 0 | Republican Senate = 0, Democrat Senate = 1 |
| SupremeCourtJustices | JHarlan2 | 1955-03-16 | 84th Congress, Democratic 48-47 | Republican Senate = 1, Democrat Senate = 0 | Republican Senate = 0, Democrat Senate = 1 |
| SupremeCourtJustices | AMKennedy | 1988-02-03 | 100th Congress, Democratic 55-45 | Republican Senate = 1, Democrat Senate = 0 | Republican Senate = 0, Democrat Senate = 1 |

These four rows had been coded by hand. They now agree with the file's own `SenateDates`
sheet, as every other row in the Supreme Court and district sheets already did. After the
correction, 7 justices were confirmed by a Republican Senate (O'Connor, Scalia, Roberts,
Alito, Gorsuch, Kavanaugh, Barrett), and no Democratic president's nominee was.

Note that the `SenateDates` sheet splits the 83rd Congress (1953-1955) at each change in
the numerical majority. Justice Warren (confirmed 1954-03-01) therefore falls in a
Democratic period, although Republicans kept organizational control of that Senate.

## 2026-10-07

One district judge was linked to the wrong Federal Judicial Center record.

| Sheet | Judge | Field | Was | Now |
| --- | --- | --- | --- | --- |
| DistrictJudges | 5004, Allgood, Harlan Hobart | `confirmdate` | 1953-07-31 | 1962-02-05 |
| DistrictJudges | 5004, Allgood, Harlan Hobart | `nid` | 1381551 | 1377126 |
| DistrictJudges | 5004, Allgood, Harlan Hobart | `republicannom` | 1 | 0 |

The old row carried the FJC record of Harlan H. Grooms (judge 5055, `nid` 1381551), an
Eisenhower appointee confirmed on 1953-07-31. Allgood was nominated by President Kennedy
and confirmed on 1962-02-05. The Senate-majority columns for this row are unchanged,
because the Senate had a Democratic majority on both dates.

No other cell in any sheet changed. The U.S. District Court Database 2013–2019 extension
(release 0.3.x) uses this version of the file.

## 2026-03-14

First public release.
