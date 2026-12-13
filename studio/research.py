"""Read bounded documents as data. Save exact source spans with page numbers."""

import hashlib
import ipaddress
import re
import socket
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

from .measure import save

MAX_BYTES = 36 * 1024 * 1024


def clean(text):
    return re.sub(r"\s+", " ", text.replace("\x00", " ")).strip()


def public_url(url):
    parsed = urlsplit(url)
    if (
        parsed.scheme not in ("http", "https")
        or parsed.username
        or parsed.password
        or not parsed.hostname
    ):
        raise ValueError("Use a public web document")
    if parsed.port not in (None, 80, 443):
        raise ValueError("Unsupported document port")
    for addr in socket.getaddrinfo(parsed.hostname, parsed.port or 443):
        if not ipaddress.ip_address(addr[4][0]).is_global:
            raise ValueError("Local network documents are disabled")


def fetch(url):
    for _ in range(5):
        public_url(url)
        with requests.get(
            url,
            headers={"User-Agent": "MechanismStudio/1.0 (educational research)"},
            stream=True,
            timeout=(6, 25),
            allow_redirects=False,
        ) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["location"])
                continue
            r.raise_for_status()
            data = bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data) > MAX_BYTES:
                    raise ValueError("Document too large. Select a chapter.")
            return bytes(data)
    raise ValueError("Redirect limit reached")


def extract(data, source, pages=None):
    if len(data) > MAX_BYTES:
        raise ValueError("Select a smaller document")
    if data.startswith(b"%PDF"):
        import pymupdf

        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            lo, hi = pages or (1, len(pdf))
            if not 1 <= lo <= hi <= len(pdf):
                raise ValueError("Check page range")
            content = [
                (j + 1, clean(pdf[j].get_text(sort=True))) for j in range(lo - 1, hi)
            ]
    elif re.search(b"<(html|!doctype|article|body)", data[:10000], re.IGNORECASE):
        soup = BeautifulSoup(data, "html.parser")
        for bad in soup.select("script,style,nav,footer,aside,form,svg,noscript"):
            bad.decompose()
        content = [
            (
                None,
                clean(
                    (soup.find("article") or soup.find("main") or soup).get_text(" ")
                ),
            )
        ]
    else:
        content = [(None, clean(data.decode("utf-8-sig")))]
    if not any(x for _, x in content):
        raise ValueError("No machine-readable text. This document needs OCR.")
    return {
        "source": source,
        "sha256": hashlib.sha256(data).hexdigest(),
        "sections": content,
    }


def document(src, pages=None):
    if src.startswith(("https://", "http://")):
        url = src.replace("arxiv.org/abs/", "arxiv.org/pdf/")
        return extract(fetch(url), url, pages)
    file = Path(src)
    if file.stat().st_size > MAX_BYTES:
        raise ValueError("Document exceeds size limit")
    return extract(file.read_bytes(), file.name, pages)


def topic_name(text):
    return (
        re.sub(
            r"^(?:please )?(?:teach me |explain |what is |how does )?(?:how )?(?:the )?",
            "",
            text.strip(),
            flags=re.IGNORECASE,
        )
        .rstrip("?. ")
        .removesuffix(" works")
    )


def passages(docs, topic, limit=11200):
    terms = {t for t in re.findall(r"\w+", topic.lower()) if len(t) > 3}
    pool = []
    for d, doc in enumerate(docs):
        for j, (page, section) in enumerate(doc["sections"]):
            for n in range(0, len(section), 1120):
                part = section[n : n + 1220]
                if not part:
                    continue
                score = sum(min(4, part.lower().count(w)) for w in terms) / max(
                    1, len(terms)
                )
                score += 2 * bool(
                    re.search(
                        r"\b(result[s]?|limitation[s]?|experiment[s]?|conclusion|methodology|abstract)\b",
                        part,
                        re.IGNORECASE,
                    )
                )
                score += 5 * (n == j == 0) + 1 / (1 + n + j)
                if page and "Table" in part and re.search(r"\d+\.\d+", part):
                    score += 2
                if "navigation" in part.lower() or part.count(" v4.") > 5:
                    score -= 6
                pool.append((score, d, j, n, page, part))
    picked = []
    used = 0
    for row in sorted(pool, reverse=True):
        if used + len(row[-1]) > limit:
            continue
        picked.append(row)
        used += len(row[-1])
    return [
        {"id": f"S{i + 1}", "source": docs[d]["source"], "page": page, "text": part}
        for i, (_, d, j, n, page, part) in enumerate(
            sorted(picked, key=lambda r: r[1:4])
        )
    ]


def research(topic, source, pages, project):
    docs = [document(x, pages) for x in source]
    for n, doc in enumerate(docs):
        save(project / "inputs" / f"document-{n + 1}.json", doc)
    spans = passages(docs, topic)
    save(
        project / "research.json",
        {
            "documents": [
                {k: v for k, v in d.items() if k != "sections"} for d in docs
            ],
            "passages": spans,
        },
    )
    return spans
