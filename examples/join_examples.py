"""Short examples of the joins Judge_Link.xlsx was built for.

    python3 examples/join_examples.py senate
    python3 examples/join_examples.py scdb SCDB_FILE.csv joined.csv
    python3 examples/join_examples.py songer SONGER_FILE.csv joined.csv
    python3 examples/join_examples.py carp-manning CARP_MANNING_FILE.xlsx joined.csv
    python3 examples/join_examples.py fjc federal-judicial-service.csv joined.csv

You supply the other database; examples/README.md says where to download each one. A row whose
judge is not in the workbook stays in the result with blank columns, and is counted at the end.
Needs Python 3.8 or later and no packages.
"""
import csv
import sys

sys.dont_write_bytecode = True  # so the next line does not leave a __pycache__ folder behind
from export_sheets import read_workbook

# Songer gave some judges a second code, mostly after a move to another circuit. These are the
# recodes in the "Merger of appeals court data" section of its documentation, which the
# workbook's ids follow, with one correction: it prints 516 for 1106, but 1106 is Peter Fay,
# who is 515 in its own judge list. (346 is left out: that judge has a row in the workbook.)
SONGER_RECODE = dict(pair.split(":") for pair in """
    218:722 536:542 624:722 970:971 973:970 1007:808 1015:819
    1101:502 1102:510 1104:514 1106:515 1107:521 1108:523 1109:524 1110:570
    1111:530 1112:534 1113:537 1114:540 1115:545 1116:554 1117:555 1118:556
""".split())


def senate_majority(day, periods):
    """The party with the Senate majority on a day written YYYY-MM-DD; None before 1901."""
    for period in periods:
        # Dates in this form sort correctly as text. The current period has no Enddate yet.
        if period["Startdate"] <= day <= (period["Enddate"] or "9999"):
            return "Republican" if period["Republican_majority"] == "1" else "Democratic"
    return None


def senate():
    """SenateDates: look up the majority on each confirmation date. Needs no other file."""
    periods = sheet("SenateDates")
    for name, date, flag in [("SupremeCourtJustices", "Confirmation Date", "Republican Senate"),
                             ("DistrictJudges", "confirmdate", "Republican_majority")]:
        judges = sheet(name)
        same = 0
        for judge in judges:
            party = "Republican" if judge[flag] == "1" else "Democratic"
            same += senate_majority(judge[date], periods) == party
        print(f"{name}: SenateDates gives the same majority as the sheet's own columns "
              f"for {same:,} of {len(judges):,} judges")


def scdb(path, out):
    """Supreme Court Database, justice-centered file: one row per justice in each case."""
    # Join on the name, not the number: for seven justices, justicenum is not SCDB's number.
    justices = {justice["justice Name"]: justice for justice in sheet("SupremeCourtJustices")}
    write_joined(out, ((vote, justices.get(vote["justiceName"])) for vote in read_table(path)),
                 ["nid", "Confirmation Date", "presparty", "Republican Senate", "Democrat Senate"])


def songer(path, out):
    """Songer Courts of Appeals Database, 1925-1996: one row per case, up to 15 judges in it."""
    judges = {judge["ids"]: judge for judge in sheet("CircuitJudges")}

    def votes():  # one row per judge, with the column names used in Songer's documentation
        for case in read_table(path):
            for marker in range(1, 16):
                code = case[f"codej{marker}"].split(".")[0]  # some programs save 101 as 101.0
                if code in ("", "0", "9999", "99999"):
                    continue  # no judge recorded in this position
                vote = case["direct1" if marker == 1 else f"j{marker}vote1"]
                row = {"casenum": case["casenum"], "year": case["year"], "marker": marker,
                       "codej": code, "jvote": vote}
                yield row, judges.get(SONGER_RECODE.get(code, code))

    write_joined(out, votes(), ["ids", "nid", "LastName", "republicannom",
                                "Republican_majority", "Democrat_majority"])


def carp_manning(path, out):
    """Carp-Manning U.S. District Court Database: one row per decision, with one judge."""
    judges = {judge["judge"]: judge for judge in sheet("DistrictJudges")}
    write_joined(out, ((case, judges.get(case["judge"])) for case in read_table(path)),
                 ["nid", "confirmdate", "republicannom",
                  "Republican_majority", "Democrat_majority"])


def fjc(path, out):
    """FJC directory: add confirmation and service dates, which CircuitJudges does not have."""
    first = {}  # a judge has one row per appointment; keep the first to each kind of court
    for job in sorted(read_table(path), key=lambda job: int(job["Sequence"])):
        first.setdefault((job["nid"], job["Court Type"]), job)

    def appointments():
        for judge in sheet("CircuitJudges"):
            # Songer ids above 1300 are district judges who sat on a circuit panel.
            court = "U.S. District Court" if int(judge["ids"]) > 1300 else "U.S. Court of Appeals"
            yield judge, first.get((judge["nid"], court))

    write_joined(out, appointments(), ["Court Name", "Appointing President", "Confirmation Date",
                                       "Commission Date", "Termination Date"])


def sheet(name):
    """The rows of one of the workbook's sheets, as {column name: value}."""
    header, *rows = read_workbook()[name]
    return [dict(zip(header, row)) for row in rows]


def read_table(path):
    """The rows of a CSV file, or of an .xlsx file's first sheet, as {column name: value}."""
    if path.lower().endswith(".xlsx"):
        header, *rows = next(iter(read_workbook(path).values()))
        yield from (dict(zip(header, row)) for row in rows)
    else:
        # surrogateescape carries accents through unchanged, whatever the file's encoding.
        with open(path, newline="", encoding="utf-8-sig", errors="surrogateescape") as file:
            yield from csv.DictReader(file)


def write_joined(out, pairs, columns):
    """Write each (row, match) pair as one line: the row, then these columns of its match."""
    rows = matched = 0
    with open(out, "w", newline="", encoding="utf-8", errors="surrogateescape") as file:
        writer = csv.writer(file, lineterminator="\n")
        for row, match in pairs:
            if rows == 0:
                writer.writerow([*row, *columns])
            writer.writerow([*row.values(), *(match[c] if match else "" for c in columns)])
            rows += 1
            matched += match is not None
    print(f"{out}: {rows:,} rows, {matched:,} matched, {rows - matched:,} without a match")


JOINS = {"scdb": scdb, "songer": songer, "carp-manning": carp_manning, "fjc": fjc}

if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["senate"]:
        senate()
    elif len(arguments) == 3 and arguments[0] in JOINS:
        JOINS[arguments[0]](*arguments[1:])
    else:
        sys.exit(__doc__)
