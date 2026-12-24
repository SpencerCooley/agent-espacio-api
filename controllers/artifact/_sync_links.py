"""
Internal helper to sync linked_asset_ids between artifacts and assets.

When an artifact's content.linked_asset_ids changes, this updates
each linked asset's file_meta.linked_artifact_ids accordingly.
Maintains bidirectional reference integrity without needing a join table.
"""

from uuid import UUID
from sqlalchemy.orm import Session

from models.asset import Asset
from models.artifact import Artifact


def _safe_uuid(val: str) -> UUID | None:
    try:
        return UUID(str(val))
    except (ValueError, TypeError):
        return None


def _collect_tiptap_image_asset_ids(nodes: list, ids: set[str]) -> None:
    """Recursively collect asset IDs from TipTap image nodes."""
    for node in nodes:
        if not isinstance(node, dict):
            continue
        if node.get("type") == "image":
            attrs = node.get("attrs")
            if isinstance(attrs, dict):
                asset_id = attrs.get("data-asset-id")
                if not asset_id:
                    src = attrs.get("src")
                    if isinstance(src, str) and "/assets/" in src and "/download" in src:
                        parts = src.split("/")
                        for i, part in enumerate(parts):
                            if part == "assets" and i + 1 < len(parts):
                                asset_id = parts[i + 1]
                                break
                if asset_id and _safe_uuid(asset_id):
                    ids.add(str(asset_id))
        children = node.get("content")
        if isinstance(children, list):
            _collect_tiptap_image_asset_ids(children, ids)


def extract_linked_asset_ids(content: dict | None) -> set[str]:
    """Extract linked_asset_ids from artifact content."""
    if not content or not isinstance(content, dict):
        return set()
    
    ids: set[str] = set()
    
    # Notes: linked_asset_ids at top level
    raw = content.get("linked_asset_ids", [])
    if isinstance(raw, list):
        ids.update({str(aid) for aid in raw if aid})

    # Notes: also scan TipTap image nodes for asset references (agents may
    # omit or send a stale top-level linked_asset_ids list)
    doc_nodes = content.get("content")
    if isinstance(doc_nodes, list):
        _collect_tiptap_image_asset_ids(doc_nodes, ids)

    # Maps: extract from geojson feature associations
    geojson = content.get("geojson")
    if isinstance(geojson, dict):
        features = geojson.get("features", [])
        if isinstance(features, list):
            for feature in features:
                if isinstance(feature, dict):
                    properties = feature.get("properties", {})
                    if isinstance(properties, dict):
                        associations = properties.get("associations", [])
                        if isinstance(associations, list):
                            for assoc in associations:
                                if isinstance(assoc, dict) and assoc.get("type") == "asset":
                                    asset_id = assoc.get("id")
                                    if asset_id:
                                        ids.add(str(asset_id))
    
    # Galleries: extract from items array
    items = content.get("items", [])
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                asset_id = item.get("asset_id")
                if asset_id:
                    ids.add(str(asset_id))
    
    return ids


def sync_artifact_asset_links(
    db: Session,
    artifact: Artifact,
    old_linked_ids: set[str] | None = None,
) -> None:
    """
    Sync artifact-to-asset links after creation or update.

    Adds/removes this artifact's ID from each linked asset's
    file_meta.linked_artifact_ids based on the diff.
    """
    new_ids = extract_linked_asset_ids(artifact.content)
    old_ids = old_linked_ids or set()

    added = new_ids - old_ids
    removed = old_ids - new_ids

    artifact_id_str = str(artifact.id)

    if added:
        valid_uuids = [uid for uid in (_safe_uuid(aid) for aid in added) if uid]
        if valid_uuids:
            assets = db.query(Asset).filter(Asset.id.in_(valid_uuids)).all()
            for asset in assets:
                if not asset.file_meta:
                    asset.file_meta = {}
                linked = asset.file_meta.get("linked_artifact_ids", [])
                if artifact_id_str not in linked:
                    linked.append(artifact_id_str)
                asset.file_meta["linked_artifact_ids"] = linked

    if removed:
        valid_uuids = [uid for uid in (_safe_uuid(aid) for aid in removed) if uid]
        if valid_uuids:
            assets = db.query(Asset).filter(Asset.id.in_(valid_uuids)).all()
            for asset in assets:
                if asset.file_meta and "linked_artifact_ids" in asset.file_meta:
                    linked = asset.file_meta["linked_artifact_ids"]
                    if artifact_id_str in linked:
                        linked.remove(artifact_id_str)
                    asset.file_meta["linked_artifact_ids"] = linked

    if added or removed:
        db.commit()


def remove_artifact_from_all_links(
    db: Session,
    artifact: Artifact,
) -> None:
    """
    Remove this artifact's ID from all assets it was linked to.

    Called when an artifact is deleted.
    """
    linked_ids = extract_linked_asset_ids(artifact.content)
    if not linked_ids:
        return

    artifact_id_str = str(artifact.id)

    valid_uuids = [uid for uid in (_safe_uuid(aid) for aid in linked_ids) if uid]
    if valid_uuids:
        assets = db.query(Asset).filter(Asset.id.in_(valid_uuids)).all()
        for asset in assets:
            if asset.file_meta and "linked_artifact_ids" in asset.file_meta:
                linked = asset.file_meta["linked_artifact_ids"]
                if artifact_id_str in linked:
                    linked.remove(artifact_id_str)
                asset.file_meta["linked_artifact_ids"] = linked

    # Intentionally no db.commit() here — the caller (delete_artifact) commits once at the end
