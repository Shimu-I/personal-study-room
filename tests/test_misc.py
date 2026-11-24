"""Backup and password check."""
import io
import zipfile

from app import auth, backup


def test_backup_contains_data_and_skips_exports(tmp_path):
    for rel in ("documents/books/c1/a.pdf", "database/study/x.bin", "chat_history/c1.json",
                "activity/events.jsonl", "exports/out.docx", "documents/practice/cards.json.tmp"):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"data")
    (tmp_path / "settings.json").write_text("{}")
    names = zipfile.ZipFile(io.BytesIO(backup.build_backup(str(tmp_path)))).namelist()
    assert "documents/books/c1/a.pdf" in names and "chat_history/c1.json" in names and "settings.json" in names
    assert "BACKUP_INFO.txt" in names
    assert not any(n.startswith("exports/") or n.endswith(".tmp") for n in names)
    assert backup.backup_size(str(tmp_path)) == 4 * 4 + 2


def test_human_size():
    assert backup.human_size(10) == "10 B" and backup.human_size(2048) == "2.0 KB"


def test_password_compare():
    assert auth.check_password("secret", "secret")
    assert not auth.check_password("Secret", "secret")
    assert not auth.check_password("", "secret")


def test_every_logged_kind_has_a_label_and_labels_are_unique():
    """Regression: two different events once shared the kind "review" (one label hid the other)."""
    import re, pathlib
    from app import activity
    root = pathlib.Path(__file__).resolve().parent.parent / "app"
    kinds = set()
    for path in root.rglob("*.py"):
        kinds |= set(re.findall(r"""activity\.log\(\s*["'](\w+)["']""", path.read_text(encoding="utf-8")))
        kinds |= set(re.findall(r"""\blog\(\s*["'](\w+)["']""", path.read_text(encoding="utf-8")))
    missing = kinds - set(activity.KIND_LABELS)
    assert not missing, missing
    src = (root / "activity.py").read_text(encoding="utf-8")
    block = src[src.index("KIND_LABELS = {"):src.index("}", src.index("KIND_LABELS = {"))]
    keys = re.findall(r'^\s*"(\w+)":', block, flags=re.M)
    assert len(keys) == len(set(keys)), "duplicate key in KIND_LABELS"
