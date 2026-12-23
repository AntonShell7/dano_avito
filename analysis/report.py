"""Reproduce the aggregated figures used on the project page."""
import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["buyer_id", "item_id"]


def clean(raw):
    """Sample used for the presentation. Keep the original Excel row order."""
    assert raw.shape == (83_841, 26), "Expected the original Avito worksheet"
    frame = raw.copy()
    frame.loc[frame["price"] < 0, "price"] = float("nan")
    age = "buyer_tenure_months"
    changed = frame.groupby(KEY).nunique(dropna=False).gt(1)
    only_age = changed[age] & changed.sum(axis=1).eq(1)
    mask = pd.MultiIndex.from_frame(frame[KEY]).isin(changed.index[only_age])
    versions = frame.loc[mask].drop_duplicates().copy()
    ages = versions.groupby(KEY)[age]
    assert ages.size().eq(2).all() and (ages.max() - ages.min()).eq(1).all()
    versions[age] = ages.transform("median")
    frame = pd.concat([frame.loc[~mask], versions.drop_duplicates(KEY)]).sort_index()
    frame = frame.drop_duplicates()
    assert len(frame) == 80_998
    # Two anomalously priced listings, followed by one extreme view count.
    frame = frame.loc[~frame["item_id"].isin([10808, 14679])]
    assert len(frame) == 80_994
    frame = frame.loc[frame["view_count"] != 460].reset_index(drop=True)
    assert len(frame) == 80_993 and frame.has_contact.sum() == 36_921
    assert len(frame.drop_duplicates(KEY)) == 80_360
    return frame


def views(group):
    """Each point stores [observations, contacts]. Pool the tail from 10 onwards."""
    buckets = group.groupby(group.view_count.clip(upper=10)).has_contact
    points = buckets.agg(["size", "sum"]).reindex(range(1, 11))
    assert points["size"].sum() == len(group) and points["size"].min() > 0
    return points.astype(int).values.tolist()


def matched(frame):
    """Compare same-day outcomes with the prior day's visitors to the same ad."""
    unique = frame.loc[~frame.duplicated(KEY, keep=False)].copy()
    unique["same"] = unique.contact_day_number.eq(unique.view_day_number).astype(int)
    day = ["item_id", "view_day_number"]
    prior = unique.groupby(day, as_index=False).agg(previous=("same", "mean"))
    prior["view_day_number"] += 1
    visits = unique.merge(prior, on=day, validate="many_to_one")
    keep = day + ["same", "previous"]
    pairs = visits.loc[visits.view_count.eq(2), keep].merge(
        visits.loc[visits.view_count.eq(3), keep], on="item_id", suffixes=("_2", "_3")
    )
    pairs = pairs.loc[(pairs.view_day_number_2 - pairs.view_day_number_3).abs() >= 2]
    # First average within each ad, then give every ad the same weight.
    ads = pairs.groupby("item_id")[["same_2", "same_3", "previous_2", "previous_3"]].mean()
    assert (len(pairs), len(ads)) == (1889, 472)
    return {"ads": len(ads), **(100 * ads.mean()).round(6).to_dict()}


def summarize(frame):
    assert set(frame.has_contact) == {0, 1}
    sources = {"all": views(frame)}
    for source in ("recommendations", "search", "other"):
        sources[source] = views(frame.loc[frame.traffic_source.eq(source)])
    for i, point in enumerate(sources["all"]):
        assert point == [sum(group[i][j] for group in list(sources.values())[1:]) for j in (0, 1)]
    rec = frame.loc[frame.traffic_source.eq("recommendations") & frame.has_category_history.eq(1)]
    width = rec.unique_items_viewed_in_category
    breadth = []
    for mask in [width.between(2, 6), width.ge(38)]:
        rates = rec.loc[mask].groupby("view_count").has_contact.mean()
        breadth.append(round(float(100 * (rates[3] - rates[2])), 6))
    return {"sources": sources, "matched": matched(frame), "breadth": breadth}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", type=Path, help="Local path to Dataset_Avito.xlsx")
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    stats = summarize(clean(pd.read_excel(args.xlsx, sheet_name="Sheet1")))
    target = ROOT / "docs" / "data.js"
    content = "const REPORT = " + json.dumps(stats, indent=2) + ";\n"
    if args.check:
        if target.read_text(encoding="utf-8") != content:
            raise SystemExit("Data differs from docs/data.js")
        print("All aggregate figures match.")
    else:
        target.write_text(content, encoding="utf-8")
        print("Updated", target)


if __name__ == "__main__":
    main()
