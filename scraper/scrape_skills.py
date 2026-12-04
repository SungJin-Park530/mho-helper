import argparse
import csv
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


LIST_URL = "https://gamewith.ai/monster-hunter-outlanders/ko/skills"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9",
}


def get_soup(session, url):
    response = session.get(url, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.content, "html.parser")


def skill_urls(soup):
    base = urlsplit(LIST_URL)
    prefix = base.path.rstrip("/") + "/"
    urls = []
    seen = set()
    for link in soup.select("a[href]"):
        url = urljoin(LIST_URL, link["href"])
        parts = urlsplit(url)
        slug = parts.path.removeprefix(prefix)
        if (
            parts.netloc != base.netloc
            or not parts.path.startswith(prefix)
            or not slug
            or "/" in slug.rstrip("/")
        ):
            continue
        canonical_url = f"{base.scheme}://{base.netloc}{prefix}{slug.rstrip('/')}"
        if canonical_url not in seen:
            seen.add(canonical_url)
            urls.append(canonical_url)
    return urls


def parse_skill(soup):
    heading = soup.select_one("h1")
    levels = soup.select_one("section#levels")
    if heading is None or levels is None:
        raise ValueError("스킬 제목 또는 레벨 표를 찾을 수 없습니다")

    name = heading.get_text(" ", strip=True)
    if not name:
        raise ValueError("스킬명이 비어 있습니다")

    summary = levels.find_previous_sibling()
    if summary is None:
        summary = heading.find_parent("header")
        summary = summary.parent if summary is not None else heading.parent
    if summary is None:
        raise ValueError("스킬 설명을 찾을 수 없습니다")
    description_element = summary.find("p", recursive=False)
    description = (description_element or summary).get_text(" ", strip=True)
    description = " ".join(description.split())
    if not description:
        raise ValueError("스킬 설명이 비어 있습니다")

    rows = levels.select("tbody tr")
    if not rows:
        raise ValueError("레벨별 효과가 없습니다")
    effects = []
    for row in rows:
        cells = row.find_all("td", recursive=False)
        if len(cells) < 2:
            raise ValueError("레벨 행에 셀이 부족합니다")
        match = re.search(r"\d+", cells[0].get_text(" ", strip=True))
        if match is None:
            raise ValueError("레벨 숫자를 찾을 수 없습니다")
        level = int(match.group())
        if level != len(effects) + 1:
            raise ValueError("레벨 번호가 1부터 연속되지 않습니다")
        raw_text = " ".join(cells[1].get_text(" ", strip=True).split())
        effects.append({"name": name, "level": level, "raw_text": raw_text})

    page_text = " ".join(
        str(text).strip()
        for text in soup.find_all(string=True)
        if not text.find_parent(["script", "style", "nav", "footer"])
        and not text.find_parent("section", id="set-skills")
    )
    category = "세트" if any(term in page_text for term in ("세트 스킬", "세트 효과")) else "일반"
    return {
        "name": name,
        "category": category,
        "max_level": len(rows),
        "description": description,
    }, effects


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def positive_integer(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("1 이상의 정수를 입력하세요")
    return number


def main():
    parser = argparse.ArgumentParser(description="스킬 데이터를 CSV로 추출합니다")
    parser.add_argument("--limit", type=positive_integer, help="처리할 스킬의 최대 개수")
    args = parser.parse_args()

    skills = []
    effects = []
    with requests.Session() as session:
        session.headers.update(HEADERS)
        urls = skill_urls(get_soup(session, LIST_URL))
        if not urls:
            raise RuntimeError("목록에서 스킬 상세 페이지 링크를 찾지 못했습니다")
        if args.limit is not None:
            urls = urls[:args.limit]
        for index, url in enumerate(urls, 1):
            time.sleep(0.3)
            try:
                skill, skill_effects = parse_skill(get_soup(session, url))
                skills.append(skill)
                effects.extend(skill_effects)
                print(f"[{index}/{len(urls)}] {skill['name']} 완료", flush=True)
            except Exception as error:
                print(f"[{index}/{len(urls)}] 실패: {url} ({error})", flush=True)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_DIR / "Skills.csv", ("name", "category", "max_level", "description"), skills)
    write_csv(OUTPUT_DIR / "Skill_Effects.csv", ("name", "level", "raw_text"), effects)
    print(f"완료: 스킬 {len(skills)}개, 효과 {len(effects)}개 ({OUTPUT_DIR})")


if __name__ == "__main__":
    main()