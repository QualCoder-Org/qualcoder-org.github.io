#!/usr/bin/env python3
"""Mirror recent WordPress.com posts into a Zensical blog."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from html import escape
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlencode, urljoin, urlparse, urlunparse
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from markdownify import MarkdownConverter

API_URL = "https://public-api.wordpress.com/wp/v2/sites/qualcoder.wordpress.com/posts"
DEFAULT_AFTER = "2026-10-05T00:00:00Z"
USER_AGENT = "QualCoderWordPressMirror/1.0"
MAX_IMAGE_BYTES = 20 * 1024 * 1024
IMAGE_EXTENSIONS = {
    "image/avif": ".avif",
    "image/gif": ".gif",
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
ALLOWED_IFRAME_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
    "player.vimeo.com",
}


class MirrorError(RuntimeError):
    pass


class WordPressConverter(MarkdownConverter):
    def convert_iframe(self, el, text, parent_tags=None):
        src = el.get("src", "")
        if not allowed_iframe(src):
            return ""
        title = el.get("title") or "Embedded video"
        width = el.get("width", "640")
        height = el.get("height", "360")
        if not str(width).isdigit():
            width = "640"
        if not str(height).isdigit():
            height = "360"
        return (
            "\n\n"
            f'<iframe src="{escape(src, quote=True)}" '
            f'title="{escape(title, quote=True)}" width="{width}" height="{height}" '
            'loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
            "allowfullscreen></iframe>\n\n"
        )


def parse_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def fetch_posts(after: str, timeout: int) -> list[dict]:
    after_date = parse_datetime(after)
    posts = []
    page = 1

    while True:
        query = urlencode(
            {
                "per_page": 100,
                "page": page,
                "after": after,
                "status": "publish",
                "orderby": "date",
                "order": "asc",
                "_embed": "author",
            }
        )
        request = Request(
            f"{API_URL}?{query}",
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
        )

        try:
            with urlopen(request, timeout=timeout) as response:
                batch = json.load(response)
                total_pages = int(response.headers.get("X-WP-TotalPages", page))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:500]
            raise MirrorError(
                f"WordPress API returned HTTP {exc.code}: {detail}"
            ) from exc

        for post in batch:
            published = parse_datetime(post.get("date_gmt") or post["date"])
            if published > after_date:
                posts.append(post)

        if page >= total_pages or not batch:
            break

        page += 1

    posts.sort(
        key=lambda post: parse_datetime(post.get("date_gmt") or post["date"])
    )
    return posts


def plain_text(value: str) -> str:
    text = BeautifulSoup(value, "html.parser").get_text(" ")
    return " ".join(text.split())


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def post_date(post: dict) -> date:
    return date.fromisoformat(post["date"][:10])


def post_author(post: dict) -> str:
    authors = post.get("_embedded", {}).get("author", [])
    if not authors:
        return ""
    return authors[0].get("slug") or authors[0].get("name") or ""


def normalized_link(value: str) -> str:
    parsed = urlparse(value)
    path = re.sub(r"/+$", "", parsed.path)
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            path,
            "",
            "",
            "",
        )
    )


def allowed_iframe(src: str) -> bool:
    parsed = urlparse(src)
    hostname = (parsed.hostname or "").lower()

    if parsed.scheme != "https" or hostname not in ALLOWED_IFRAME_HOSTS:
        return False

    if hostname == "player.vimeo.com":
        return parsed.path.startswith("/video}")

    return parsed.path.startswith("/embed/")


def generated_wordpress_id(path: Path) -> int | None:
    if not path.is_file():
        return None

    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None

    parts = text.split("---", 2)
    if len(parts) < 3:
        return None

    match = re.search(
        r"(?m)^wordpress_id:\s*[\"']?(\d+)[\"']?\s*$",
        parts[1],
    )
    return int(match.group(1)) if match else None


def prepare_targets(
    posts: list[dict],
    posts_dir: Path,
) -> tuple[dict[int, Path], dict[int, Path]]:
    targets: dict[int, Path] = {}
    existing_generated: dict[int, Path] = {}

    if posts_dir.is_dir():
        for path in posts_dir.glob("*.md"):
            wordpress_id = generated_wordpress_id(path)
            if wordpress_id is None:
                continue

            if wordpress_id in existing_generated:
                raise MirrorError(
                    f"WordPress ID {wordpress_id} occurs in both "
                    f"{existing_generated[wordpress_id]} and {path}"
                )

            existing_generated[wordpress_id] = path

    target_ids: dict[Path, int] = {}

    for post in posts:
        wordpress_id = int(post["id"])
        slug = slugify(post.get("slug", "")) or f"post-{wordpress_id}"
        target = posts_dir / f"{post_date(post).isoformat()}-{slug}.md"

        if target in target_ids and target_ids[target] != wordpress_id:
            raise MirrorError(f"Several WordPress posts map to {target}")

        target_ids[target] = wordpress_id

        if target.exists():
            existing_id = generated_wordpress_id(target)
            if existing_id != wordpress_id:
                raise MirrorError(
                    f"Refusing to overwrite manual or unrelated post {target}; "
                    f"WordPress ID {wordpress_id} needs a different filename"
                )

        targets[wordpress_id] = target

    return targets, existing_generated


def download_image(url: str, timeout: int) -> tuple[bytes, str]:
    request = Request(url, headers={"User-Agent": USER_AGENT})

    with urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get_content_type()

        if content_type not in IMAGE_EXTENSIONS:
            raise MirrorError(
                f"Unsupported image content type {content_type!r} for {url}"
            )

        data = response.read(MAX_IMAGE_BYTES + 1)

    if len(data) > MAX_IMAGE_BYTES:
        raise MirrorError(f"Image exceeds {MAX_IMAGE_BYTES} bytes: {url}")

    if not data:
        raise MirrorError(f"Empty image: {url}")

    return data, content_type


def image_filename(url: str, content_type: str) -> str:
    basename = Path(unquote(urlparse(url).path)).stem
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", basename).strip(".-")[:80]
    stem = stem or "image"
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]

    return f"{digest}-{stem}{IMAGE_EXTENSIONS[content_type]}"


def localize_images(
    soup: BeautifulSoup,
    post: dict,
    images_root: Path,
    dry_run: bool,
    timeout: int,
) -> None:
    wordpress_id = int(post["id"])

    for image in soup.find_all("img"):
        source = ""

        for attribute in ("data-orig-file", "data-large-file", "src"):
            value = image.get(attribute)
            if value:
                source = str(value)
                break

        if not source:
            image.decompose()
            continue

        source = urljoin(post["link"], source)

        if urlparse(source).scheme not in {"http", "https"}:
            image.decompose()
            continue

        image["src"] = source

        if dry_run:
            print(f"  image: {source}")
            continue

        try:
            data, content_type = download_image(source, timeout)
            filename = image_filename(source, content_type)
            target = images_root / str(wordpress_id) / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        except Exception as exc:
            print(
                f"warning: could not mirror image {source}: {exc}",
                file=sys.stderr,
            )
            continue

        public_path = f"/images/blog/{wordpress_id}/{filename}"
        image["src"] = public_path

        parent = image.parent
        if parent and parent.name == "a":
            href = str(parent.get("href", ""))
            if (
                normalized_link(href) == normalized_link(source)
                or "/wp-content/uploads/" in href
            ):
                parent["href"] = public_path


def sanitize_and_convert(
    post: dict,
    images_root: Path,
    link_map: dict[str, str],
    dry_run: bool,
    timeout: int,
) -> str:
    soup = BeautifulSoup(post["content"]["rendered"], "html.parser")

    forbidden_tags = [
        "script",
        "style",
        "noscript",
        "form",
        "object",
        "embed",
        "link",
        "meta",
        "base",
        "svg",
        "math",
        "template",
    ]

    for tag in soup.find_all(forbidden_tags):
        tag.decompose()

    for iframe in soup.find_all("iframe"):
        src = str(iframe.get("src", ""))

        if not allowed_iframe(src):
            iframe.decompose()
            continue

        allowed_attributes = {"src", "title", "width", "height", "allow"}
        iframe.attrs = {
            key: value
            for key, value in iframe.attrs.items()
            if key in allowed_attributes
        }

    localize_images(soup, post, images_root, dry_run, timeout)

    for tag in soup.find_all(True):
        for attribute in list(tag.attrs):
            lowered = attribute.lower()
            if lowered.startswith("on") or lowered in {
                "style",
                "srcset",
                "sizes",
            }:
                del tag.attrs[attribute]

    for anchor in soup.find_all("a", href=True):
        href = str(anchor["href"])

        if href.startswith("/") and not href.startswith("//"):
            anchor.attrs = {
                key: value
                for key, value in anchor.attrs.items()
                if key in {"href", "title"}
            }
            continue

        absolute = urljoin(post["link"], href)
        scheme = urlparse(absolute).scheme.lower()

        if scheme not in {"http", "https", "mailto", "tel"}:
            del anchor["href"]
            continue

        if scheme in {"http", "https"}:
            local = link_map.get(normalized_link(absolute))

            if local:
                fragment = urlparse(absolute).fragment
                anchor["href"] = local + (
                    f"#{fragment}" if fragment else ""
                )
            else:
                anchor["href"] = absolute

        anchor.attrs = {
            key: value
            for key, value in anchor.attrs.items()
            if key in {"href", "title"}
        }

    converter = WordPressConverter(
        heading_style="ATX",
        bullets="-",
    )
    body = converter.convert(str(soup))

    return re.sub(r"\n{3,}", "\n\n", body).strip()


def render_post(post: dict, body: str) -> str:
    title = plain_text(post["title"]["rendered"])
    lines = [
        "---",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        f"date: {post_date(post).isoformat()}",
    ]

    author = post_author(post)
    if author:
        lines.append(f"author: {json.dumps(author, ensure_ascii=False)}")

    modified = post.get("modified_gmt") or post.get("modified") or ""

    lines.extend(
        [
            f"wordpress_id: {int(post['id'])}",
            f"wordpress_url: {json.dumps(post['link'], ensure_ascii=False)}",
            f"wordpress_modified: {json.dumps(modified, ensure_ascii=False)}",
            "---",
            "",
            body,
            "",
        ]
    )

    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--after",
        default=DEFAULT_AFTER,
        help="Only import posts published after this ISO date",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show imports without writing files",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = args.repo_root.resolve()
    posts_dir = repo_root / "docs" / "blog" / "posts"
    images_root = repo_root / "docs" / "images" / "blog"

    try:
        parse_datetime(args.after)
        posts = fetch_posts(args.after, args.timeout)
        targets, existing_generated = prepare_targets(posts, posts_dir)

        link_map = {
            normalized_link(post["link"]): (
                f"/blog/posts/{targets[int(post['id'])].stem}/"
            )
            for post in posts
        }

        if not posts:
            print("No new WordPress posts found.")
            return 0

        for post in posts:
            wordpress_id = int(post["id"])
            target = targets[wordpress_id]
            title = plain_text(post["title"]["rendered"])

            action = "Would import" if args.dry_run else "Importing"
            print(f"{action} {wordpress_id}: {title}")
            print(f"  post: {target.relative_to(repo_root)}")

            body = sanitize_and_convert(
                post,
                images_root,
                link_map,
                args.dry_run,
                args.timeout,
            )

            if args.dry_run:
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                render_post(post, body),
                encoding="utf-8",
            )

            previous = existing_generated.get(wordpress_id)
            if previous and previous != target:
                previous.unlink()

        result = "Validated" if args.dry_run else "Imported"
        print(f"{result} {len(posts)} WordPress posts.")
        return 0

    except (
        MirrorError,
        OSError,
        ValueError,
        KeyError,
        json.JSONDecodeError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
