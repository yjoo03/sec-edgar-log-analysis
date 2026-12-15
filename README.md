# SEC EDGAR Web Log Analysis

**English** | [한국어](README.ko.md)

Public companies file their reports to the SEC's EDGAR database, and EDGAR publishes logs of who requested which filing. The IPs in those logs are partly anonymized, but they still reveal **where** readers are and **what** they read.

This project joins one day of EDGAR access logs (Jan 1, 2017, a sample of about 175,000 requests) with the filing pages they point to. It answers questions such as which regions send heavy automated traffic, which industries get the most attention, and which US states' companies are read from abroad.

Built with Python, pandas, regular expressions, GeoPandas and Graphviz.

## What I built

**`edgar_utils.py`**

- `lookup_region(ip)` maps an IP to a country or region. EDGAR hides the last part of each IP with letters (`104.197.32.ihd`), so the letters are replaced and the IP is converted to an integer. The region is then found with **binary search** (`bisect`) over about 175,000 sorted IP ranges instead of scanning every row.
- `Filing` parses an EDGAR filing page with **regular expressions**: valid dates, the SIC industry code, business and mailing addresses, and the state code.

**`analysis.ipynb`**

1. Load the access log from a zip file with pandas.
2. Map every IP to a region and measure the share of high-volume IPs (more than 300 requests) in each region.
3. Parse about 1,800 filing pages into `Filing` objects.
4. Join the logs with the filings to count requests by industry and by hour, draw a country-to-state graph and map filer addresses.

## Results

- The sampled requests transferred about **24.8 GB** in total, and **3.5%** of them returned an error (status code 400 or higher).
- Most crawler traffic came from the **United States**.
- The most requested industries were **pharmaceutical preparations** (SIC 2834, 984 requests), **oil and gas field services** (SIC 1389, 656) and **crude petroleum and natural gas** (SIC 1311, 550).

Which US states' filings were read from Australia, France, Indonesia and Viet Nam:

![Country to state graph](images/country_state_graph.svg)

Filer addresses in the eastern US, colored by ZIP code:

![ZIP code map](images/zip_map.png)

## Run it

```bash
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```

The Graphviz graph also needs the Graphviz program (`brew install graphviz` on macOS).

## Project structure

```
edgar_utils.py      IP-to-region lookup and filing parser
analysis.ipynb      the analysis, with outputs
data/               access log sample, filing pages, IP ranges, map shapes
images/             figures used in this README
```

## Data

- EDGAR log file data set and filing pages: U.S. Securities and Exchange Commission (https://www.sec.gov/dera/data/edgar-log-file-data-set.html)
- US state boundaries: U.S. Census Bureau cartographic boundary file (cb_2018_us_state_20m)
- IP-to-region table and data samples were provided with the course.

## Background

This started as a course project in CS 320 at the University of Wisconsin–Madison. Parts 1–3 were done with a teammate and Part 4 was individual work. This repository is a cleaned-up version for my portfolio.
