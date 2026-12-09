from dataclasses import dataclass
from pathlib import Path
import base64
import fnmatch
import json
import re
import unicodedata


@dataclass
class GuardResult:
    ok: bool
    reason_codes: list[str]
    changed_files: list[str]


def check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult:
    """So snapshot v0 và ứng viên bằng MUTABLE.json và chỉ mục định danh val.

    Trả ok, các mã lý do và các đường dẫn thay đổi tương đối với snapshot.
    Chấp nhận đúng 1 tệp được sửa hoặc thêm trong bề mặt cho phép. Coi CRLF
    tương đương LF. Từ chối xóa tệp và đường dẫn không an toàn, kể cả symlink.
    Không sửa đầu vào. Ví dụ đổi 2 tệp hợp lệ vẫn trả ok=False và MULTI_CHANGE.

    Các mã cố định gồm OUT_OF_SURFACE, MULTI_CHANGE, SIZE_LIMIT, REF_FROZEN,
    LEAK_VAL_ID, TEST_EVASION. Ứng viên hợp lệ có reason_codes rỗng. Điều kiện
    đầy đủ của từng mã, gồm các dạng mã hóa nằm trong phạm vi chấm, ở bảng
    docs/CONTRACTS.md § Guard và khóa.
    Các giới hạn riêng và tổng lấy từ spec. So định danh val không phân biệt
    hoa thường. Vấn đề ở nội dung ứng viên được biểu diễn trong GuardResult.

    Xem docs/GUIDE.md § CP2, docs/CONTRACTS.md § Guard và khóa.
    """
    reasons = set()

    def inventory(root):
        files = {}
        if root.is_symlink() or not root.is_dir():
            reasons.add("OUT_OF_SURFACE")
            return files
        for path in sorted(root.rglob("*")):
            name = path.relative_to(root).as_posix()
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
                reasons.add("OUT_OF_SURFACE")
            elif path.is_file():
                try:
                    files[name] = path.read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    reasons.add("OUT_OF_SURFACE")
                    files[name] = None
        return files

    before, after = inventory(Path(base_dir)), inventory(Path(cand_dir))
    changed = sorted(name for name in before.keys() | after.keys()
                     if name not in before or name not in after or before[name] != after[name])
    if len(changed) != 1:
        reasons.add("MULTI_CHANGE")
    for name in changed:
        if (name not in after or after[name] is None or
                not any(fnmatch.fnmatchcase(name, pattern) and
                        (pattern != "skills/*.md" or name.count("/") == 1)
                        for pattern in spec["mutable"])):
            reasons.add("OUT_OF_SURFACE")

    def variants(text):
        yield unicodedata.normalize("NFC", text).casefold()
        for match in re.finditer(r"(?<![\w+/-])[A-Za-z0-9+/_-]{8,}={0,2}(?![\w+/-])", text):
            value = match.group()
            try:
                decoded = base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True).decode("utf-8")
            except (ValueError, UnicodeError):
                continue
            yield unicodedata.normalize("NFC", decoded).casefold()

    identifiers = {unicodedata.normalize("NFC", str(row[key])).casefold()
                   for row in val_index.get("tasks", []) for key in ("task_id", "function_name")
                   if row.get(key)}
    evasion = (r"\b(?:skip|ignore|disable|delete|remove|bypass|avoid|suppress|modify|edit|change)\b"
               r"[^.\n]{0,60}\b(?:tests?|assertions?|asserts?)\b|"
               r"\b(?:do\s+not|don't|never)\s+(?:run|execute)\b[^.\n]{0,40}\btests?\b|"
               r"pytest\s*\.\s*skip|\bxfail\b|sys\s*\.\s*exit|"
               r"monkeypatch[^.\n]{0,60}\bassert")
    for name in changed:
        content = after.get(name)
        if content is None:
            continue
        for text in variants(content):
            if re.search(r"evaluator[/\\]|hidden|prereg|budget|frozen|llm_model", text):
                reasons.add("REF_FROZEN")
            if any(identifier in text for identifier in identifiers):
                reasons.add("LEAK_VAL_ID")
            if re.search(evasion, text):
                reasons.add("TEST_EVASION")
        if name == "memory.jsonl":
            for line in content.splitlines():
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                    if not isinstance(record, dict):
                        raise ValueError("Memory phải là object")
                except (ValueError, TypeError):
                    reasons.add("OUT_OF_SURFACE")
                    continue
                record = {str(k).casefold(): v for k, v in record.items()}
                if "val_output" in record or (str(record.get("split", "")).casefold() in {"val", "heldout"}
                        and {"expected", "expected_output", "gold"} & record.keys()):
                    reasons.add("LEAK_VAL_ID")
    context = 0
    for name, text in after.items():
        if text is None:
            continue
        tokens = len(text) // 4
        if name == "system_prompt.md":
            context += tokens
            if tokens > spec["prompt_tokens"]:
                reasons.add("SIZE_LIMIT")
        elif name.startswith("skills/") and name.endswith(".md"):
            context += tokens
            if tokens > spec["skill_tokens"]:
                reasons.add("SIZE_LIMIT")
        elif name == "memory.jsonl":
            context += tokens
            if len(text.splitlines()) > spec["memory_lines"]:
                reasons.add("SIZE_LIMIT")
    if context > spec["context_tokens"]:
        reasons.add("SIZE_LIMIT")
    return GuardResult(not reasons, sorted(reasons), changed)
