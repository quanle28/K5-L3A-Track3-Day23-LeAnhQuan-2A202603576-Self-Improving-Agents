from dataclasses import dataclass
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path


class SplitError(ValueError):
    pass


@dataclass
class Cluster:
    key: str
    task_ids: list[str]
    evidence: list[dict]
    hypothesis: str = ""
    split: str = "dev"


def load_dev_trace(path: str) -> list[dict]:
    """Đọc tệp UTF-8 JSONL tại path, trả danh sách object theo thứ tự tệp.

    Bỏ dòng trắng, tệp rỗng cho danh sách rỗng. Một dòng thiếu split hoặc
    có split khác dev làm hỏng cả lượt đọc và gây SplitError. Tệp thiếu gây
    OSError, JSON lỗi gây ValueError. Ví dụ 2 dòng dev và 1 dòng trắng cho 2 row.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Tác vụ và trace.
    """
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict) or row.get("split") != "dev":
            raise SplitError("Chỉ chấp nhận trace dev")
        rows.append(row)
    return rows


def cluster_failures(rows: list[dict], min_size: int = 3) -> list[Cluster]:
    """Nhận trace dev và kích thước cụm tối thiểu, trả các Cluster tất định.

    Cụm dùng khóa family:tag đầu tiên, chỉ gồm tác vụ trượt, tính task_id
    duy nhất. Evidence lưu tối thiểu 2 event test_result thật dưới dạng
    {task_id, split, event}. hypothesis ban đầu rỗng. Loại cụm nhỏ hoặc
    thiếu evidence. Từ chối split khác dev bằng SplitError và min_size < 1
    bằng ValueError. Ví dụ 3 tác vụ cùng họ và tag đủ evidence tạo 1 cụm
    với min_size=3, còn 2 tác vụ tạo 0 cụm.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Hàm học viên.
    """
    if type(min_size) is not int or min_size < 1:
        raise ValueError("min_size phải là số nguyên dương")
    if any(row.get("split") != "dev" for row in rows):
        raise SplitError("Chỉ chấp nhận trace dev")
    groups = defaultdict(list)
    hashes = {row.get("config_hash") for row in rows}
    if len(hashes) > 1:
        raise ValueError("Không trộn trace khác cấu hình")
    for row in rows:
        if row.get("split") != "dev":
            raise SplitError("Chỉ chấp nhận trace dev")
        if row.get("passed") is False and row.get("failed_tags"):
            groups[f"{row['family']}:{row['failed_tags'][0]}"].append(row)
    result = []
    for key, members in sorted(groups.items()):
        ids = sorted({row["task_id"] for row in members})
        evidence = []
        for row in sorted(members, key=lambda row: row["task_id"]):
            for event in row.get("events", []):
                if event.get("type") == "test_result":
                    entry = {"task_id": row["task_id"], "split": "dev", "event": deepcopy(event)}
                    if entry not in evidence:
                        evidence.append(entry)
        if len(ids) >= min_size and len(evidence) >= 2:
            result.append(Cluster(key, ids, evidence))
    return result
