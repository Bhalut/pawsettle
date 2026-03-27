from __future__ import annotations

import hashlib


def compute_file_sha256(uploaded_file) -> str:
    hasher = hashlib.sha256()
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    for chunk in uploaded_file.chunks():
        hasher.update(chunk)
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    return hasher.hexdigest()
