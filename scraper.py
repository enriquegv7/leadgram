import sys
import re
import argparse
from datetime import datetime
from pathlib import Path

import instaloader
import pandas as pd


def get_args() -> tuple[str, str]:
    parser = argparse.ArgumentParser(description="Extract Instagram followers data")
    parser.add_argument("username", nargs="?", help="Instagram username to scrape")
    parser.add_argument("format", nargs="?", choices=["csv", "excel"], default="csv")
    args = parser.parse_args()

    username = args.username or input("Instagram username: ").strip()
    fmt = args.format or input("Output format [csv/excel] (default: csv): ").strip() or "csv"
    return username, fmt


def extract_email(profile: instaloader.Profile) -> str:
    # Check official business email first, then fall back to regex in bio
    if profile.business_email:
        return profile.business_email
    if profile.biography:
        match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", profile.biography)
        if match:
            return match.group()
    return ""


def fetch_followers(username: str) -> list[dict]:
    loader = instaloader.Instaloader(
        quiet=True,
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        save_metadata=False,
    )

    try:
        target = instaloader.Profile.from_username(loader.context, username)
    except instaloader.exceptions.ProfileNotExistsException:
        print(f"Error: profile '{username}' does not exist.")
        sys.exit(1)

    if target.is_private:
        print(f"Error: profile '{username}' is private. You must follow them or log in.")
        sys.exit(1)

    rows = []
    try:
        for follower in target.get_followers():
            rows.append({
                "username": follower.username,
                "full_name": follower.full_name,
                "email": extract_email(follower),
                "biography": follower.biography,
                "external_url": follower.external_url or "",
                "followers": follower.followers,
                "is_business": follower.is_business_account,
                "profile_url": f"https://www.instagram.com/{follower.username}/",
            })
    except instaloader.exceptions.TooManyRequestsException:
        print("Warning: Instagram rate limit hit. Partial results saved.")

    return rows


def save_results(rows: list[dict], username: str, fmt: str) -> Path:
    df = pd.DataFrame(rows)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = "xlsx" if fmt == "excel" else "csv"
    path = Path(f"followers_{username}_{timestamp}.{ext}")

    if fmt == "excel":
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False, encoding="utf-8-sig")

    return path


def print_summary(rows: list[dict], path: Path) -> None:
    total = len(rows)
    with_email = sum(1 for r in rows if r["email"])
    businesses = sum(1 for r in rows if r["is_business"])

    print(f"\nSaved: {path}")
    print(f"Total followers extracted : {total}")
    print(f"With email                : {with_email} ({with_email / total * 100:.1f}%)" if total else "With email: 0")
    print(f"Business accounts         : {businesses}")


def main() -> None:
    username, fmt = get_args()
    print(f"Fetching followers of @{username}...")
    rows = fetch_followers(username)
    path = save_results(rows, username, fmt)
    print_summary(rows, path)


if __name__ == "__main__":
    main()
