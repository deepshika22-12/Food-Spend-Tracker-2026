# Food Spend Tracker and Analysis

- `index.html`: tracker that records food spending in the browser and exports a CSV.
- `analyze.py`: summarises that CSV with pandas and matplotlib.

## Run the analysis

    pip install pandas matplotlib
    python analyze.py food-spend-2026.csv

This creates `findings.md` and a `charts/` folder.

## Data notes

- "exact" entries are single purchases with their dates.
- "estimate" entries are visits × usual price for a month, recalled from memory.
  They are excluded from the median bill and weekday analysis.
- The CSV shows your personal spending. Commit it only if you are happy for it to be public.
