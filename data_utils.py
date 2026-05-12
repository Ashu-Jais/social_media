from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd

COLUMNS = [
    "User_ID",
    "Age",
    "Gender",
    "Platform",
    "Daily_Usage_Time (minutes)",
    "Posts_Per_Day",
    "Likes_Received_Per_Day",
    "Comments_Received_Per_Day",
    "Messages_Sent_Per_Day",
    "Dominant_Emotion",
]

NUMERIC_COLUMNS = [
    "User_ID",
    "Age",
    "Daily_Usage_Time (minutes)",
    "Posts_Per_Day",
    "Likes_Received_Per_Day",
    "Comments_Received_Per_Day",
    "Messages_Sent_Per_Day",
]

GENDERS = {"Male", "Female", "Non-binary"}
GENDER_FIXES = {"Marie": "Male"}
PLATFORM_FIXES = {
    "facebook": "Facebook",
    "instagram": "Instagram",
    "linkedin": "LinkedIn",
    "snapchat": "Snapchat",
    "telegram": "Telegram",
    "twitter": "Twitter",
    "whatsapp": "WhatsApp",
}
EMOTION_FIXES = {"Agression": "Anger"}


def _normalize_platform(value: str) -> str:
    return PLATFORM_FIXES.get(value.casefold(), value)


def _repair_row(raw_row: list[str]) -> tuple[list[str] | None, list[str]]:
    row = [value.strip() for value in raw_row]
    fixes: list[str] = []

    if not row or all(not value for value in row):
        return None, fixes

    if len(row) == 11 and row[-2] == "":
        row.pop(-2)
        fixes.append("removed_empty_column")
    elif (
        len(row) == 11
        and row[1] in GENDERS
        and row[2].isdigit()
        and row[3] in GENDERS
    ):
        row.pop(1)
        fixes.append("removed_duplicate_gender")
    elif len(row) == 9 and row[0].isdigit() and row[1] in GENDERS:
        row.insert(1, "")
        fixes.append("inserted_missing_age")

    if len(row) != len(COLUMNS):
        return None, fixes + [f"skipped_bad_length_{len(row)}"]

    user_id, age, gender, platform, daily, posts, likes, comments, messages, emotion = row

    if age in GENDERS and gender.isdigit():
        age, gender = gender, age
        fixes.append("swapped_age_gender")

    normalized_gender = GENDER_FIXES.get(gender, gender)
    if normalized_gender != gender:
        gender = normalized_gender
        fixes.append("normalized_gender")

    normalized_platform = _normalize_platform(platform)
    if normalized_platform != platform:
        platform = normalized_platform
        fixes.append("normalized_platform")

    normalized_emotion = EMOTION_FIXES.get(emotion, emotion)
    if normalized_emotion != emotion:
        emotion = normalized_emotion
        fixes.append("normalized_emotion")

    return [
        user_id,
        age,
        gender,
        platform,
        daily,
        posts,
        likes,
        comments,
        messages,
        emotion,
    ], fixes


def load_social_dataset(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    cleaned_rows: list[list[str]] = []
    repaired_rows = 0
    skipped_rows = 0

    with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)

        for raw_row in reader:
            row, fixes = _repair_row(raw_row)
            if row is None:
                if fixes:
                    skipped_rows += 1
                continue

            if fixes:
                repaired_rows += 1

            cleaned_rows.append(row)

    df = pd.DataFrame(cleaned_rows, columns=COLUMNS)

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")

    for column in ("Gender", "Platform", "Dominant_Emotion"):
        df[column] = df[column].astype("string")

    summary_parts = []
    if repaired_rows:
        summary_parts.append(f"repaired {repaired_rows} rows")
    if skipped_rows:
        summary_parts.append(f"skipped {skipped_rows} malformed rows")

    if summary_parts:
        print(f"{path.name}: {len(df)} rows loaded ({', '.join(summary_parts)})")
    else:
        print(f"{path.name}: {len(df)} rows loaded")

    return df
