#!/usr/bin/env python3
"""对国家社科基金年度项目论证稿执行机械合规检查。"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree


REQUIRED_SECTIONS = (
    "选题说明",
    "选题依据",
    "研究内容",
    "创新之处",
    "预期成果",
    "参考文献",
)
RISKY_INNOVATION_TERMS = ("首次", "首创", "唯一", "填补空白", "国内外尚无", "完全解决")
PLACEHOLDER_TERMS = ("TODO", "TBD", "XXX", "待补", "待核验")
DEFAULT_IDENTITY_LABELS = ("申请人", "课题负责人", "责任单位", "工作单位")


def read_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise ValueError(f"无法读取 DOCX：{exc}") from exc

    root = ElementTree.fromstring(xml)
    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{namespace}p"):
        text = "".join(node.text or "" for node in paragraph.iter(f"{namespace}t"))
        if text.strip():
            paragraphs.append(text)
    return "\n".join(paragraphs)


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return read_docx(path)
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8")
    raise ValueError("仅支持 .md、.txt 和 .docx；旧版 .doc 请先转换为 .docx")


def visible_char_count(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def marker_pattern(section: str) -> re.Pattern[str]:
    return re.compile(rf"(?:^|\n)\s*(?:#+\s*)?[\[【]?\s*{re.escape(section)}\s*[\]】]?")


def locate_sections(text: str) -> dict[str, tuple[int, int]]:
    found: list[tuple[int, int, str]] = []
    for section in REQUIRED_SECTIONS:
        match = marker_pattern(section).search(text)
        if match:
            found.append((match.start(), match.end(), section))
    found.sort()
    locations: dict[str, tuple[int, int]] = {}
    for index, (_, content_start, section) in enumerate(found):
        content_end = found[index + 1][0] if index + 1 < len(found) else len(text)
        locations[section] = (content_start, content_end)
    return locations


def parse_named_line(text: str, labels: tuple[str, ...]) -> str | None:
    label_pattern = "|".join(re.escape(label) for label in labels)
    match = re.search(rf"(?:{label_pattern})\s*[:：]\s*([^\n|]+)", text)
    return match.group(1).strip() if match else None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="待检查的 Markdown、纯文本或 DOCX")
    parser.add_argument("--anonymous", action="store_true", help="启用匿名活页检查")
    parser.add_argument("--identity-term", action="append", default=[], help="可能泄露身份的姓名或单位，可重复")
    parser.add_argument("--title", help="显式提供课题名称")
    parser.add_argument("--keywords", help="显式提供关键词，以空格、逗号或分号分隔")
    parser.add_argument("--max-title-chars", type=int, default=40)
    parser.add_argument("--max-topic-description-chars", type=int, default=300)
    parser.add_argument("--max-argument-chars", type=int, default=7000)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    warnings: list[str] = []
    info: list[str] = []

    try:
        text = read_text(args.path.expanduser().resolve())
    except (OSError, ValueError, ElementTree.ParseError) as exc:
        print(f"[ERROR] {exc}")
        return 2

    if not text.strip():
        print("[ERROR] 文件没有可检查文本")
        return 2

    locations = locate_sections(text)
    missing = [section for section in REQUIRED_SECTIONS if section not in locations]
    if missing:
        errors.append(f"缺少标准章节标记：{'、'.join(missing)}")

    if "选题说明" in locations:
        start, end = locations["选题说明"]
        count = visible_char_count(text[start:end])
        info.append(f"选题说明启发式字符数：{count}")
        if count > args.max_topic_description_chars:
            errors.append(f"选题说明约 {count} 字符，超过阈值 {args.max_topic_description_chars}")

    present = [(section, locations[section]) for section in REQUIRED_SECTIONS if section in locations]
    if present:
        argument_start = min(bounds[0] for _, bounds in present)
        argument_end = max(bounds[1] for _, bounds in present)
        argument_text = text[argument_start:argument_end]
        count = visible_char_count(argument_text)
        info.append(f"课题论证启发式字符数：{count}")
        if count > args.max_argument_chars:
            errors.append(f"课题论证约 {count} 字符，超过阈值 {args.max_argument_chars}")
    else:
        argument_text = text

    title = args.title or parse_named_line(text, ("课题名称", "项目名称"))
    if title:
        count = visible_char_count(title)
        info.append(f"课题名称启发式字符数：{count}")
        if count > args.max_title_chars:
            errors.append(f"课题名称约 {count} 字符，超过阈值 {args.max_title_chars}")
    else:
        warnings.append("未识别课题名称；可用 --title 提供后检查")

    keywords_text = args.keywords or parse_named_line(text, ("关键词",))
    if keywords_text:
        keywords = [item for item in re.split(r"[\s,，;；]+", keywords_text) if item]
        info.append(f"关键词数量：{len(keywords)}")
        if len(keywords) > 3:
            errors.append(f"关键词共 {len(keywords)} 个，超过阈值 3")
    else:
        warnings.append("未识别关键词；可用 --keywords 提供后检查")

    innovation_text = ""
    if "创新之处" in locations:
        start, end = locations["创新之处"]
        innovation_text = text[start:end]
    for term in RISKY_INNOVATION_TERMS:
        if term in innovation_text:
            warnings.append(f"创新部分含高风险绝对化表述：{term}")

    for term in PLACEHOLDER_TERMS:
        if term.lower() in text.lower():
            warnings.append(f"文件仍含占位或待核验标记：{term}")

    if args.anonymous:
        identity_terms = [term.strip() for term in args.identity_term if term.strip()]
        for term in (*DEFAULT_IDENTITY_LABELS, *identity_terms):
            if term in argument_text:
                warnings.append(f"匿名论证可能包含身份线索：{term}")
        if not identity_terms:
            warnings.append("未提供姓名或单位词，无法完成定向匿名检查")

    for message in errors:
        print(f"[ERROR] {message}")
    for message in warnings:
        print(f"[WARN] {message}")
    for message in info:
        print(f"[INFO] {message}")
    print(f"检查完成：{len(errors)} 个错误，{len(warnings)} 个警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
