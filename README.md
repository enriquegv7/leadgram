# leadgram

CLI tool to extract public follower data from an Instagram profile and export it to CSV or Excel.

## Requirements

- Python 3.11+
- Instagram account not required for public profiles (rate limits are stricter without login)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

**With arguments:**
```bash
python scraper.py <username> [csv|excel]
```

**Examples:**
```bash
python scraper.py natgeo csv
python scraper.py natgeo excel
```

**Interactive mode** (no arguments):
```bash
python scraper.py
# Instagram username: natgeo
# Output format [csv/excel] (default: csv): excel
```

## Output

A file named `followers_<username>_<timestamp>.[csv|xlsx]` is created in the project root.

| Column | Description |
|---|---|
| username | Instagram handle |
| full_name | Display name |
| email | Business email or email found in bio |
| biography | Profile bio text |
| external_url | Link in bio |
| followers | Follower count |
| is_business | Whether it's a business account |
| profile_url | Direct link to the profile |

## Notes

- Instagram applies rate limits aggressively for unauthenticated requests. If you hit a limit, partial results are saved automatically.
- Private profiles cannot be scraped without following them and being logged in via `instaloader`.
- For large accounts, scraping all followers can take a long time due to Instagram's API limits.
