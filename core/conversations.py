"""Unified Conversation & Brain Manager across App, IDE, and CLI surfaces."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import threading
import uuid
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .paths import get_handoffs_dir, get_profile_dir, require_valid_profile_name

GEMINI_SUBDIRS = ("antigravity", "antigravity-ide", "antigravity-cli", ".antigravity-ide")
_CONVO_CACHE_LOCK = threading.Lock()
_CONVO_CACHE: Dict[tuple, Dict[str, Any]] = {}


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def _extract_title_from_brain(brain_path: Path) -> Optional[str]:
    if not brain_path.exists():
        return None
    for md_name in ("task.md", "implementation_plan.md", "walkthrough.md"):
        mp = brain_path / md_name
        if mp.exists():
            try:
                for line in mp.read_text(encoding="utf-8", errors="ignore").splitlines():
                    s = line.strip()
                    if s.startswith("# "):
                        return s[2:].strip()[:80]
            except OSError:
                pass
    return None


def _extract_summary_from_db(db_path: Path) -> tuple[Optional[str], Optional[str]]:
    title, workspace = None, None
    try:
        conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
        cur = conn.cursor()
        tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        for tbl in tables:
            cols = [c[1] for c in cur.execute(f"PRAGMA table_info('{tbl}')").fetchall()]
            text_cols = [
                c for c in cols
                if any(k in c.lower() for k in ("title", "name", "summary", "workspace", "path", "text", "content"))
            ]
            if not text_cols:
                continue
            rows = cur.execute(f"SELECT {', '.join(text_cols)} FROM '{tbl}' LIMIT 25").fetchall()
            for row in rows:
                for col_name, val in zip(text_cols, row):
                    if not isinstance(val, str) or not val.strip():
                        continue
                    cl = col_name.lower()
                    if ("title" in cl or "summary" in cl) and not title and len(val.strip()) > 2:
                        title = val.strip().splitlines()[0][:80]
                    if ("workspace" in cl or "path" in cl) and not workspace and (":" in val or "/" in val):
                        workspace = val.strip()[:120]
        conn.close()
    except Exception:
        pass
    return title, workspace


def _find_transcript_file(brain_path: Path) -> Optional[Path]:
    for cand in (
        brain_path / ".system_generated" / "logs" / "transcript.jsonl",
        brain_path / "transcript.jsonl",
    ):
        if cand.exists():
            return cand
    return None


def count_conversations(profile_name: str) -> int:
    """Fast conversation count using filename scan only (no SQLite or brain reads)."""
    require_valid_profile_name(profile_name, allow_default=True)
    pdir = get_profile_dir(profile_name)
    seen_ids = set()
    for sub in GEMINI_SUBDIRS:
        conv_dir = pdir / ".gemini" / sub / "conversations"
        if not conv_dir.exists():
            continue
        try:
            with os.scandir(conv_dir) as it:
                for entry in it:
                    low = entry.name.lower()
                    if not (low.endswith(".db") or low.endswith(".pb")):
                        continue
                    if not entry.is_file():
                        continue
                    seen_ids.add(entry.name.rsplit(".", 1)[0])
        except OSError:
            continue
    return len(seen_ids)


def list_conversations(profile_name: str) -> List[Dict[str, Any]]:
    """Scan conversations across antigravity, antigravity-ide, and antigravity-cli."""
    require_valid_profile_name(profile_name, allow_default=True)
    pdir = get_profile_dir(profile_name)
    seen_ids = set()
    results: List[Dict[str, Any]] = []

    for sub in GEMINI_SUBDIRS:
        gdir = pdir / ".gemini" / sub
        conv_dir = gdir / "conversations"
        brain_dir = gdir / "brain"
        if not conv_dir.exists():
            continue

        try:
            entries = list(os.scandir(conv_dir))
        except OSError:
            continue

        for dentry in entries:
            low = dentry.name.lower()
            if not (low.endswith(".db") or low.endswith(".pb")):
                continue
            try:
                if not dentry.is_file():
                    continue
                st = dentry.stat()
            except OSError:
                continue

            cid = dentry.name.rsplit(".", 1)[0]
            if cid in seen_ids:
                continue
            seen_ids.add(cid)

            entry = Path(dentry.path)
            c_brain = brain_dir / cid
            brain_exists = False
            brain_mtime_ns = 0
            tf_size = 0
            tf_mtime_ns = 0
            try:
                b_st = c_brain.stat()
                brain_exists = True
                brain_mtime_ns = b_st.st_mtime_ns
                for tf_cand in (
                    c_brain / ".system_generated" / "logs" / "transcript.jsonl",
                    c_brain / "transcript.jsonl",
                ):
                    try:
                        tfs = tf_cand.stat()
                        tf_size = tfs.st_size
                        tf_mtime_ns = tfs.st_mtime_ns
                        break
                    except OSError:
                        continue
            except OSError:
                pass

            cache_key = (dentry.path, profile_name, st.st_mtime_ns, st.st_size, brain_mtime_ns, tf_mtime_ns, tf_size)
            with _CONVO_CACHE_LOCK:
                cached = _CONVO_CACHE.get(cache_key)
            if cached is not None:
                results.append({**cached, "artifacts": list(cached["artifacts"])})
                continue

            artifacts = []
            title = None
            if brain_exists:
                for af in ("task.md", "implementation_plan.md", "walkthrough.md"):
                    af_path = c_brain / af
                    if af_path.exists():
                        artifacts.append(af)
                        if title is None:
                            try:
                                for line in af_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                                    s = line.strip()
                                    if s.startswith("# "):
                                        title = s[2:].strip()[:80]
                                        break
                            except OSError:
                                pass
                if tf_mtime_ns:
                    artifacts.append("transcript")

            workspace = None
            ext = "." + dentry.name.rsplit(".", 1)[1].lower()
            if ext == ".db":
                db_title, db_ws = _extract_summary_from_db(entry)
                title = title or db_title
                workspace = db_ws

            rec = {
                "id": cid,
                "profile": profile_name,
                "surface": sub,
                "ext": ext,
                "file_path": str(entry),
                "brain_dir": str(c_brain) if brain_exists else None,
                "artifacts": artifacts,
                "title": title or f"Conversation {cid[:8]}",
                "workspace": workspace,
                "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                "mtime_ts": st.st_mtime,
                "size_bytes": st.st_size,
                "size_formatted": format_size(st.st_size),
                "transcript_bytes": tf_size,
            }
            with _CONVO_CACHE_LOCK:
                if len(_CONVO_CACHE) > 4000:
                    _CONVO_CACHE.clear()
                _CONVO_CACHE[cache_key] = rec
            results.append({**rec, "artifacts": list(artifacts)})

    results.sort(key=lambda x: x["mtime_ts"], reverse=True)
    return results


def get_conversation_preview(profile_name: str, convo_id: str) -> Dict[str, Any]:
    """Read brain artifacts and recent transcript snippets for UI preview."""
    convos = list_conversations(profile_name)
    convo = next((c for c in convos if c["id"].lower().startswith(convo_id.lower())), None)
    if not convo:
        raise FileNotFoundError(f"Conversation '{convo_id}' not found in '{profile_name}'")

    artifacts_content: Dict[str, str] = {}
    transcript_turns: List[Dict[str, str]] = []

    if convo["brain_dir"]:
        bdir = Path(convo["brain_dir"])
        for fname in ("task.md", "implementation_plan.md", "walkthrough.md"):
            fp = bdir / fname
            if fp.exists():
                try:
                    artifacts_content[fname] = fp.read_text(encoding="utf-8", errors="ignore")[:20000]
                except OSError:
                    pass

        tf = _find_transcript_file(bdir)
        if tf:
            try:
                lines = tf.read_text(encoding="utf-8", errors="ignore").splitlines()[-25:]
                for ln in lines:
                    ln = ln.strip()
                    if not ln:
                        continue
                    try:
                        obj = json.loads(ln)
                        role = str(obj.get("role") or obj.get("sender") or obj.get("type") or "entry")
                        text = obj.get("text") or obj.get("content") or obj.get("message") or ""
                        if isinstance(text, list):
                            text = " ".join(
                                str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in text
                            )
                        if text:
                            transcript_turns.append({"role": role, "text": str(text)[:1200]})
                    except Exception:
                        transcript_turns.append({"role": "raw", "text": ln[:800]})
            except OSError:
                pass

    return {
        "convo": convo,
        "artifacts": artifacts_content,
        "transcript_turns": transcript_turns,
    }


def _deep_replace_uuid_in_db(db_path: Path, old_id: str, new_id: str) -> None:
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    for tbl in tables:
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info('{tbl}')").fetchall()]
        for col in cols:
            try:
                cur.execute(
                    f"UPDATE '{tbl}' SET \"{col}\" = REPLACE(\"{col}\", ?, ?) WHERE typeof(\"{col}\")='text' AND \"{col}\" LIKE ?",
                    (old_id, new_id, f"%{old_id}%"),
                )
            except Exception:
                pass
    conn.commit()
    conn.close()


def copy_conversation(
    src_profile: str,
    convo_id: str,
    dest_profile: str,
    fork_new_id: bool = False,
) -> Dict[str, Any]:
    """Safely copy (or fork) a conversation and its brain artifacts to another profile."""
    require_valid_profile_name(src_profile, allow_default=True)
    require_valid_profile_name(dest_profile, allow_default=True)
    convos = list_conversations(src_profile)
    convo = next((c for c in convos if c["id"].lower().startswith(convo_id.lower())), None)
    if not convo:
        raise FileNotFoundError(f"Conversation '{convo_id}' not found in '{src_profile}'")

    dest_root = get_profile_dir(dest_profile) / ".gemini" / convo["surface"]
    dest_conv_dir = dest_root / "conversations"
    dest_brain_root = dest_root / "brain"
    dest_conv_dir.mkdir(parents=True, exist_ok=True)
    dest_brain_root.mkdir(parents=True, exist_ok=True)

    target_id = str(uuid.uuid4()) if fork_new_id else convo["id"]
    dest_file = dest_conv_dir / f"{target_id}{convo['ext']}"

    if convo["ext"] == ".db":
        src_conn = sqlite3.connect(f"{Path(convo['file_path']).resolve().as_uri()}?mode=ro", uri=True)
        dest_conn = sqlite3.connect(str(dest_file))
        src_conn.backup(dest_conn)
        dest_conn.close()
        src_conn.close()
        if fork_new_id:
            _deep_replace_uuid_in_db(dest_file, convo["id"], target_id)
    else:
        shutil.copy2(convo["file_path"], dest_file)

    if convo["brain_dir"] and Path(convo["brain_dir"]).exists():
        dest_brain = dest_brain_root / target_id
        if dest_brain.exists():
            shutil.rmtree(dest_brain)
        shutil.copytree(convo["brain_dir"], dest_brain)
        if fork_new_id:
            old_b = convo["id"].encode("utf-8")
            new_b = target_id.encode("utf-8")
            for root, _, files in os.walk(dest_brain):
                for f in files:
                    fp = Path(root) / f
                    try:
                        data = fp.read_bytes()
                        if old_b in data:
                            fp.write_bytes(data.replace(old_b, new_b))
                    except OSError:
                        pass

    return {
        "ok": True,
        "source_profile": src_profile,
        "dest_profile": dest_profile,
        "source_id": convo["id"],
        "target_id": target_id,
        "surface": convo["surface"],
        "title": convo["title"],
    }


def build_handoff_note(src_profile: str, dest_profile: str, convo_id: str) -> Optional[str]:
    """Generate a lightweight markdown context handoff note when switching accounts."""
    try:
        preview = get_conversation_preview(src_profile, convo_id)
    except Exception:
        return None

    c = preview["convo"]
    lines = [
        f"# Antigravity Wing Context Handoff ({src_profile} -> {dest_profile})",
        "",
        f"- **Source Conversation**: `{c['id']}` ({c['surface']})",
        f"- **Title**: {c['title']}",
        f"- **Workspace**: {c.get('workspace') or 'N/A'}",
        "",
    ]
    for k, v in (preview.get("artifacts") or {}).items():
        lines.append(f"## {k}")
        lines.append(v[:4000])
        lines.append("")
    if preview.get("transcript_turns"):
        lines.append("## Recent Turns")
        for t in preview["transcript_turns"][-6:]:
            lines.append(f"**{t['role']}**: {t['text'][:500]}")
            lines.append("")

    hdir = get_handoffs_dir()
    hdir.mkdir(parents=True, exist_ok=True)
    out = hdir / f"handoff_{dest_profile}_{c['id'][:8]}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return str(out)


def export_conversation_zip(profile_name: str, convo_id: str, output_zip: Path) -> Path:
    convos = list_conversations(profile_name)
    convo = next((c for c in convos if c["id"].lower().startswith(convo_id.lower())), None)
    if not convo:
        raise FileNotFoundError(f"Conversation '{convo_id}' not found in '{profile_name}'")

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "manifest.json",
            json.dumps({"id": convo["id"], "surface": convo["surface"], "ext": convo["ext"], "title": convo["title"]}),
        )
        zf.write(convo["file_path"], f"conversations/{convo['id']}{convo['ext']}")
        if convo["brain_dir"] and Path(convo["brain_dir"]).exists():
            broot = Path(convo["brain_dir"])
            for item in broot.rglob("*"):
                if item.is_file():
                    rel = item.relative_to(broot)
                    zf.write(item, f"brain/{convo['id']}/{rel.as_posix()}")
    return output_zip


def import_conversation_zip(zip_path: Path, dest_profile: str, fork_new_id: bool = False) -> Dict[str, Any]:
    """Import a conversation archive (.zip) into the destination profile."""
    require_valid_profile_name(dest_profile, allow_default=True)
    if not zip_path.exists():
        raise FileNotFoundError(f"Archive not found: {zip_path}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        surface = "antigravity"
        if "manifest.json" in names:
            try:
                mf = json.loads(zf.read("manifest.json").decode("utf-8"))
                cand_surface = mf.get("surface")
                if cand_surface in GEMINI_SUBDIRS:
                    surface = cand_surface
            except Exception:
                pass

        conv_entries = [n for n in names if n.startswith("conversations/") and (n.endswith(".db") or n.endswith(".pb"))]
        if not conv_entries:
            raise ValueError("Invalid conversation archive: no .db or .pb file inside conversations/")

        conv_entry = conv_entries[0]
        orig_stem = Path(conv_entry).stem
        ext = Path(conv_entry).suffix.lower()
        target_id = str(uuid.uuid4()) if fork_new_id else orig_stem

        dest_root = get_profile_dir(dest_profile) / ".gemini" / surface
        dest_conv_dir = dest_root / "conversations"
        dest_brain_dir = dest_root / "brain" / target_id
        dest_conv_dir.mkdir(parents=True, exist_ok=True)

        dest_file = dest_conv_dir / f"{target_id}{ext}"
        dest_file.write_bytes(zf.read(conv_entry))
        if fork_new_id and ext == ".db":
            _deep_replace_uuid_in_db(dest_file, orig_stem, target_id)

        dest_brain_resolved = dest_brain_dir.resolve()
        brain_prefix = f"brain/{orig_stem}/"
        for n in names:
            if n.startswith(brain_prefix) and not n.endswith("/"):
                rel = n[len(brain_prefix):]
                target_fp = (dest_brain_dir / rel).resolve()
                if not target_fp.is_relative_to(dest_brain_resolved):
                    continue
                target_fp.parent.mkdir(parents=True, exist_ok=True)
                data = zf.read(n)
                if fork_new_id:
                    data = data.replace(orig_stem.encode("utf-8"), target_id.encode("utf-8"))
                target_fp.write_bytes(data)

    return {"ok": True, "dest_profile": dest_profile, "target_id": target_id, "surface": surface}


def delete_conversation(profile_name: str, convo_id: str) -> bool:
    require_valid_profile_name(profile_name, allow_default=True)
    convos = list_conversations(profile_name)
    convo = next((c for c in convos if c["id"].lower().startswith(convo_id.lower())), None)
    if not convo:
        return False
    fp = Path(convo["file_path"])
    for p in (fp, Path(f"{fp}-wal"), Path(f"{fp}-shm")):
        if p.exists():
            p.unlink(missing_ok=True)
    if convo["brain_dir"] and Path(convo["brain_dir"]).exists():
        shutil.rmtree(convo["brain_dir"], ignore_errors=True)
    return True


def search_conversations_globally(profile_names: List[str], query: str = "") -> List[Dict[str, Any]]:
    q = query.strip().lower()
    all_items: List[Dict[str, Any]] = []
    for p in profile_names:
        for c in list_conversations(p):
            if not q or q in c["title"].lower() or q in c["id"].lower() or q in (c["workspace"] or "").lower() or q in p.lower():
                all_items.append(c)
    all_items.sort(key=lambda x: x["mtime_ts"], reverse=True)
    return all_items


def check_orphaned_conversations(profile_names: List[str]) -> List[Dict[str, Any]]:
    """Conversation Guard: detect conversations on disk missing from conversation_summaries.db."""
    orphans: List[Dict[str, Any]] = []
    for pname in profile_names:
        pdir = get_profile_dir(pname)
        indexed_ids = set()
        for sub in ("antigravity", "antigravity-ide", "antigravity-cli"):
            sum_db = pdir / ".gemini" / sub / "conversation_summaries.db"
            if not sum_db.exists():
                continue
            try:
                conn = sqlite3.connect(f"{sum_db.resolve().as_uri()}?mode=ro", uri=True)
                tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                for tbl in tables:
                    cols = [c[1] for c in conn.execute(f"PRAGMA table_info('{tbl}')").fetchall()]
                    id_cols = [c for c in cols if "id" in c.lower()]
                    for ic in id_cols:
                        for row in conn.execute(f"SELECT \"{ic}\" FROM '{tbl}'").fetchall():
                            if row and isinstance(row[0], str):
                                indexed_ids.add(row[0].strip().lower())
                conn.close()
            except Exception:
                pass

        if not indexed_ids:
            continue

        for c in list_conversations(pname):
            if c["id"].lower() not in indexed_ids:
                orphans.append(c)

    return orphans


def get_usage_analytics(profile_names: List[str]) -> Dict[str, Any]:
    """Aggregate local conversation counts, activity heatmap by date, and estimated text/tokens."""
    daily_counts: Counter[str] = Counter()
    by_profile: Dict[str, Dict[str, Any]] = {}
    total_convos = 0
    total_bytes = 0
    total_est_tokens = 0

    for pname in profile_names:
        convos = list_conversations(pname)
        p_bytes = 0
        p_tokens = 0
        for c in convos:
            total_convos += 1
            p_bytes += c["size_bytes"]
            total_bytes += c["size_bytes"]
            day = c["mtime"][:10]
            daily_counts[day] += 1

            # Rough token estimate from conversation + transcript file size (~4 chars per token)
            est_tok = (c["size_bytes"] + int(c.get("transcript_bytes") or 0)) // 4
            p_tokens += est_tok
            total_est_tokens += est_tok

        by_profile[pname] = {
            "conversations": len(convos),
            "size_bytes": p_bytes,
            "size_formatted": format_size(p_bytes),
            "estimated_tokens": p_tokens,
        }

    heatmap = [{"date": d, "count": cnt} for d, cnt in sorted(daily_counts.items())[-90:]]
    return {
        "total_conversations": total_convos,
        "total_size_bytes": total_bytes,
        "total_size_formatted": format_size(total_bytes),
        "total_estimated_tokens": total_est_tokens,
        "by_profile": by_profile,
        "heatmap": heatmap,
    }
