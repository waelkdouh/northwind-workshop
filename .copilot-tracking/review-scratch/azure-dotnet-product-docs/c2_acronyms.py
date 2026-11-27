#!/usr/bin/env python3
"""Cycle-2 L-07 / CC-7 first-use check (heuristic). A term passes in a file if its first plain-text occurrence
(outside backticks, markdown tables' ID cells and link targets) is preceded by a definition '(TERM' or 'TERM)'
or by its expansion words somewhere earlier in the same file, OR if the first occurrence line contains the expansion."""
import re, json
from pathlib import Path
P = Path("/Users/waelkdouh/Demos/northwind-workshop/docs/product")
TERMS = {"RPO": "recovery point", "RTO": "recovery time", "SFTP": "file transfer", "WCAG": "web content accessibility",
         "IaC": "infrastructure", "MVE": "minimum viable", "AVM": "azure verified", "MoSCoW": "must",
         "BRD": "business requirements", "PRD": "product requirements", "ESU": "extended", "CET": "central european",
         "VPN": "virtual private", "PaaS": "platform as a service", "SMTP": "simple mail", "DR": "disaster",
         "SQL": "structured query", "CPU": "central processing", "vCPU": "virtual", "COO": "chief operating",
         "AD": "active directory", "DNS": "domain name", "TLS": "transport layer", "IIS": "internet information",
         "RAM": "random access", "AI": "artificial intelligence", "SLO": "service level", "GA": "general availability",
         "OQ": "open question", "OPN": "open", "ASM": "assumption", "PAIR": "pair", "EU": "European Union", "CI": "continuous integration",
         "IT": "information technology", "UTC": "coordinated universal", "SM": "success measure", "NFR": "non-functional",
         "BR": "business requirement", "BA": "business area", "BC": "business case", "CS": "current state", "ES": "engineering standard",
         "CC": "convention", "UK": "", "MFA": "multi-factor", "API": "application programming", "IDs": "", "DPIA": "data protection"}
# only document-specific acronyms the product text uses in prose (skip IDs, which are defined by their block scheme)
PROSE = ["RPO", "RTO", "SFTP", "WCAG", "IaC", "MVE", "AVM", "MoSCoW", "BRD", "PRD", "ESU", "CET", "VPN", "PaaS", "SMTP", "DR", "SQL", "CPU", "vCPU", "COO", "AD", "DNS", "TLS", "IIS", "RAM", "GA", "UTC", "API", "CI", "IT"]
files = sorted(list(P.glob("*.md")) + list((P / "releases").glob("*.md")))
report = {}
for f in files:
    raw = f.read_text(encoding="utf-8")
    # remove backtick code, link targets, and file/ID tokens
    clean = re.sub(r"`[^`]*`", " ", raw)
    clean = re.sub(r"\]\([^)]*\)", "]", clean)
    clean = re.sub(r"\b(?:US|FT|EP|MVE|PAIR|OPN|ASM|OQ|ES|CS|NFR|BR|SM|CC|SD|AC|P0\d)-[A-Za-z0-9.-]+", " ", clean)
    miss = []
    for t in PROSE:
        m = re.search(rf"(?<![A-Za-z]){re.escape(t)}(?![A-Za-z])", clean)
        if not m:
            continue
        before = clean[:m.start()]
        expansion_before = bool(re.search(rf"\({re.escape(t)}[),]", before))
        self_defined = clean[max(0,m.start()-1):m.start()] == "(" and clean[m.end():m.end()+1] in (")", ",")
        expansion_after = bool(re.match(r"\s*\([A-Za-z][^)]{4,}\)", clean[m.end():m.end()+90]))
        defined = expansion_before or self_defined or expansion_after
        if not defined:
            line_no = raw[:raw.find(m.group(0))].count("\n") + 1 if m.group(0) in raw else -1
            miss.append((t, clean[max(0,m.start()-40):m.end()+20].replace("\n", " ")))
    report[str(f.relative_to(P))] = miss
tot = sum(len(v) for v in report.values())
print("files", len(files), "first-use misses (heuristic)", tot)
for k, v in report.items():
    if v:
        print(k, len(v))
        for t, ctx in v[:12]:
            print("    ", t, "|", ctx[:110])
(Path(__file__).parent / "c2_acronyms.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
