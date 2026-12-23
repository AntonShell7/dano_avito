# From views to contact on Avito

**Team Short Squeeze · DANO**

[Analysis notebook](analysis.ipynb) · [Team slides in Russian](https://docs.google.com/presentation/d/1cLWkG2NQgEjxZbl2XIl5SncJKCNLFJ0TGSoHaS1Wigc/edit?usp=drivesdk) · [Interactive report files](docs/)

How often do shoppers contact a seller when they return to the same listing? We studied 80,993 observations in clothing, footwear and accessories on Avito. A contact means a message, a call or a delivery request.

The contact rate rose from **17.68% for two views to 58.79% for three**. The gap of 41.11 percentage points was larger than either neighboring gap. We only know the total view count. A shopper could have contacted the seller before the third view.

| First visit source | 2 views | 3 views | Gap in percentage points |
|:---|---:|---:|---:|
| All sources | 17.68% | 58.79% | +41.11 |
| Recommendations | 13.06% | 52.63% | +39.57 |
| Search | 50.00% | 78.62% | +28.62 |
| Other | 56.58% | 86.67% | +30.09 |

Giving both groups the same mix of traffic sources reduces the gap to **38.33 points**. We also matched shoppers on 472 listings. The gap in same-day contacts was 28.38 points, compared with 1.93 points for visitors to those listings a day earlier. These comparisons cannot establish that prompting another visit would increase contacts.

## Explore the report

Open [docs/index.html](docs/index.html) locally in a browser. Keep the files in the same folder. Select a traffic source, then choose a point on the chart to see its contact count and sample size. The report works offline. The slides link requires internet access and may require permission from the owner.

## Reproduce the analysis

[analysis.ipynb](analysis.ipynb) is an English reconstruction of the main calculations behind the team presentation. The saved outputs let readers inspect the results without the source workbook. [analysis/report.py](analysis/report.py) contains the sample selection, traffic breakdown and matching logic shared by the notebook and the site.

The repository excludes row-level data. To rerun the analysis, put an authorized copy of the original Avito workbook in `data/Dataset_Avito.xlsx`. The code expects the worksheet `Sheet1` with 83,841 rows and 26 columns.

We tested with Python 3.14. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis/report.py data/Dataset_Avito.xlsx --check
jupyter lab analysis.ipynb
```

The check compares freshly computed chart data against [docs/data.js](docs/data.js). To regenerate the aggregate file, run the same Python command without `--check`. The script validates the original sample, so a different dataset requires reviewing the checks and the report text.

### Counting observations

After resolving disagreements in account age and removing duplicates, 80,998 rows remain. Excluding four rows for two extreme prices and a single observation with 460 views leaves 80,993 rows. Of these, 36,921 record a contact. The full sample includes 80,360 distinct shopper–listing pairs. We exclude repeated pairs only for the matched comparison.

## GitHub Pages

The static site lives in `docs/`. To publish it after pushing the repository, open **Settings → Pages**, select **Deploy from a branch**, choose **main** and **/docs**, and save. No build command or API keys are needed. See [GitHub’s publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Team

Grigory Fefelov · Arseniy Leontyev · Ivan Savinkov · Anton Sheludko

Team «Шорт Сквиз» · DANO, Avito case
