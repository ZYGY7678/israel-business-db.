# israel-business-db

Builds an offline SQLite database (plus CSV) of Israeli businesses from OpenStreetMap data.
The database uses FTS4, so it works with Android 4.4 / API 19.

Data (c) OpenStreetMap contributors, ODbL license. https://www.openstreetmap.org/copyright

## Files
- `build_db.py` - downloads the Israel OSM extract from Geofabrik and builds `businesses.db`, `businesses.csv`, `CREDITS.txt`
- `.github/workflows/build.yml` - GitHub Actions workflow (manual run) that runs the script in the cloud and saves the result as an artifact

## How to run
1. Upload all files to the repository root, keeping the path `.github/workflows/build.yml` exactly.
2. Open the Actions tab, choose "Build businesses DB", press "Run workflow".
3. After about 10-15 minutes open the run, scroll to Artifacts and download "businesses".

## Instructions for an AI assistant that has GitHub write access
Repository: https://github.com/ZYGY7678/israel-business-db. (the repository name ends with a dot).
Commit these files to the `main` branch, preserving paths exactly:
- `build_db.py`
- `.github/workflows/build.yml`
- `README.md`
Do not change the file contents. Do not trigger the workflow; the owner will start it manually from the Actions tab.
