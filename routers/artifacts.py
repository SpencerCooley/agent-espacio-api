"""
Artifacts router.

Endpoints for artifact management:
- GET /artifacts - List artifacts with optional filters
- POST /artifacts - Create a new artifact
- GET /artifacts/{artifact_id} - Get artifact metadata
- PUT /artifacts/{artifact_id} - Update artifact
- DELETE /artifacts/{artifact_id} - Delete artifact
- GET /artifacts/docs - List all artifact type definitions
- GET /artifacts/docs/{type_key} - Get specific artifact type docs
"""
from typing import Any, Optional, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from dependencies.dependencies import get_db, require_auth, get_scope
from models.user import User
from services.permissions import (
    Scope,
    assert_folder_id_in_scope,
    assert_can_read_artifact,
    assert_artifact_in_scope,
    artifact_in_scope,
    get_scope_folder_ids,
)
from types_definitions.artifact import (
    CreateArtifactRequest,
    UpdateArtifactRequest,
    ArtifactResponse,
    ArtifactListResponse,
    DeleteArtifactResponse,
    ArtifactTypeResponse,
    ArtifactTypeListResponse,
    PreviewArtifactResponse,
    CompositionResponse,
    CompositionSectionResponse,
)
from artifact_types import get_artifact_type, list_artifact_types
import controllers
from services.events import publish_event
from controllers.settings import get_public_theme

router = APIRouter(
    prefix="/artifacts",
    tags=["Artifacts"],
    responses={404: {"description": "Not found"}}
)


@router.get("", response_model=ArtifactListResponse)
async def list_artifacts(
    folder_id: UUID = None,
    type: str = None,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    List artifacts with optional filters.

    - **folder_id**: Filter by parent folder
    - **type**: Filter by artifact type key (e.g., "note")

    Results are always filtered to the principal's scope.
    """
    if folder_id is not None:
        assert_folder_id_in_scope(db, scope, folder_id)

    artifacts = controllers.artifact.list_artifacts(
        db=db,
        folder_id=folder_id,
        type=type
    )

    if not scope.is_unrestricted:
        scope_ids = get_scope_folder_ids(db, scope) or set()
        artifacts = [a for a in artifacts if a.folder_id in scope_ids]

    return ArtifactListResponse(artifacts=artifacts, total=len(artifacts))


@router.post("", response_model=ArtifactResponse, status_code=status.HTTP_201_CREATED)
async def create_artifact(
    request: CreateArtifactRequest,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Create a new artifact.

    - **name**: Display name
    - **type**: Artifact type key (see /artifacts/docs for available types)
    - **description**: Optional readme for AI context
    - **content**: Artifact content JSONB (structure depends on type)
    - **folder_id**: Parent folder ID
    """
    assert_folder_id_in_scope(
        db, scope, request.folder_id, detail="Parent folder is out of scope"
    )

    try:
        artifact = controllers.artifact.create_artifact(
            db=db,
            name=request.name,
            type=request.type,
            content=request.content,
            folder_id=request.folder_id,
            created_by=current_user,
            description=request.description,
        )
        actor = {
            "type": "user" if current_user else "agent",
            "id": str(current_user.id) if current_user else None,
            "name": current_user.email if current_user else None,
        }
        folder_id = str(request.folder_id) if request.folder_id else "00000000-0000-0000-0000-000000000001"
        publish_event(
            event_type="artifact.created",
            folder_id=folder_id,
            resource_id=str(artifact.id),
            payload={"name": artifact.name, "type": artifact.type},
            actor=actor,
        )
        publish_event(
            event_type="folder_contents_changed",
            folder_id=folder_id,
            resource_id=str(artifact.id),
            payload={"name": artifact.name},
            actor=actor,
        )
        return artifact
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/docs", response_model=ArtifactTypeListResponse)
async def list_artifact_types_docs(
    current_user: Optional[User] = Depends(require_auth),
):
    """
    List all artifact type definitions.

    Returns documentation for every supported artifact type.
    Use this to discover what artifacts are available and how to create them.
    """
    types_data = list_artifact_types()
    types = [ArtifactTypeResponse(**t) for t in types_data]

    return ArtifactTypeListResponse(types=types, total=len(types))


@router.get("/docs/{type_key}", response_model=ArtifactTypeResponse)
async def get_artifact_type_docs(
    type_key: str,
    current_user: Optional[User] = Depends(require_auth),
):
    """
    Get documentation for a specific artifact type.

    - **type_key**: The artifact type key (e.g., "note")
    """
    type_data = get_artifact_type(type_key)

    if not type_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact type '{type_key}' not found"
        )

    return ArtifactTypeResponse(**type_data)


@router.get("/{artifact_id}", response_model=ArtifactResponse)
async def get_artifact(
    artifact_id: UUID,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Get artifact metadata by ID.

    Read is allowed if in-scope or referenced by an in-scope parent artifact.
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_can_read_artifact(db, scope, artifact)
    response = ArtifactResponse.model_validate(artifact)
    response.in_scope = artifact_in_scope(db, scope, artifact)
    return response


@router.put("/{artifact_id}", response_model=ArtifactResponse)
async def update_artifact(
    artifact_id: UUID,
    request: UpdateArtifactRequest,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Update an artifact.

    All fields are optional. Only provided fields will be updated.
    Move requires both source and destination in scope.
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_artifact_in_scope(db, scope, artifact)

    if request.folder_id is not None:
        assert_folder_id_in_scope(
            db, scope, request.folder_id, detail="Destination folder is out of scope"
        )

    changed = any((
        request.name is not None and request.name != artifact.name,
        request.type is not None and request.type != artifact.type,
        request.description is not None and request.description != artifact.description,
        request.content is not None and request.content != artifact.content,
        request.meta is not None and request.meta != artifact.meta,
        request.folder_id is not None and request.folder_id != artifact.folder_id,
    ))
    if not changed:
        return artifact

    try:
        original_folder_id = str(artifact.folder_id) if artifact.folder_id else "00000000-0000-0000-0000-000000000001"
        updated = controllers.artifact.update_artifact(
            db=db,
            artifact=artifact,
            name=request.name,
            type=request.type,
            description=request.description,
            content=request.content,
            meta=request.meta,
            folder_id=request.folder_id,
        )
        new_folder_id = str(updated.folder_id) if updated.folder_id else "00000000-0000-0000-0000-000000000001"
        actor = {
            "type": "user" if current_user else "agent",
            "id": str(current_user.id) if current_user else None,
            "name": current_user.email if current_user else None,
        }
        publish_event(
            event_type="artifact.updated",
            folder_id=new_folder_id,
            resource_id=str(artifact_id),
            payload={
                "name": updated.name,
                "artifact_type": updated.type,
                "updated_at": updated.updated_at.isoformat() if updated.updated_at else None,
            },
            actor=actor,
        )

        # Emit move event if folder changed
        if new_folder_id != original_folder_id:
            publish_event(
                event_type="artifact.moved",
                folder_id=new_folder_id,
                resource_id=str(artifact_id),
                payload={"name": updated.name, "source_folder_id": original_folder_id},
                actor=actor,
            )

        return updated
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{artifact_id}", response_model=DeleteArtifactResponse)
async def delete_artifact(
    artifact_id: UUID,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Delete an artifact.

    This action cannot be undone. Requires the artifact itself to be in-scope.
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_artifact_in_scope(db, scope, artifact)

    folder_id = str(artifact.folder_id) if artifact.folder_id else "00000000-0000-0000-0000-000000000001"
    artifact_name = artifact.name
    controllers.artifact.delete_artifact(db, artifact)

    actor = {
        "type": "user" if current_user else "agent",
        "id": str(current_user.id) if current_user else None,
        "name": current_user.email if current_user else None,
    }
    publish_event(
        event_type="artifact.deleted",
        folder_id=folder_id,
        resource_id=str(artifact_id),
        payload={"name": artifact_name},
        actor=actor,
    )
    publish_event(
        event_type="folder_contents_changed",
        folder_id=folder_id,
        resource_id=str(artifact_id),
        payload={"name": artifact_name},
        actor=actor,
    )

    return DeleteArtifactResponse(deleted_artifact_id=artifact_id)


@router.post("/{artifact_id}/share", response_model=ArtifactResponse)
async def share_artifact(
    artifact_id: UUID,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Toggle public sharing for an artifact.
    
    Generates a public_magic_id when making public, clears it when making private.
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)
    
    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_artifact_in_scope(db, scope, artifact)
    
    updated = controllers.artifact.share.toggle_artifact_share(db, artifact)
    folder_id = str(updated.folder_id) if updated.folder_id else "00000000-0000-0000-0000-000000000001"
    actor = {
        "type": "user" if current_user else "agent",
        "id": str(current_user.id) if current_user else None,
        "name": current_user.email if current_user else None,
    }
    publish_event(
        event_type="artifact.updated",
        folder_id=folder_id,
        resource_id=str(artifact_id),
        payload={
            "name": updated.name,
            "artifact_type": updated.type,
            "updated_at": updated.updated_at.isoformat() if updated.updated_at else None,
        },
        actor=actor,
    )
    return updated


@router.get("/{artifact_id}/preview", response_model=PreviewArtifactResponse)
async def preview_artifact(
    artifact_id: UUID,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Get artifact data formatted for preview.
    
    Returns artifact in the same format as public view, but requires authentication.
    This allows users to preview how their artifact will appear when shared publicly
    without making it public first.
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)
    
    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_can_read_artifact(db, scope, artifact)
    
    # Get public theme for accurate preview rendering
    public_theme_pref = get_public_theme(db)
    from controllers.themes import get_public_theme_definition
    public_theme_definition = get_public_theme_definition(
        db, public_theme_pref['theme_id']
    ) if public_theme_pref['theme_id'] else None
    public_theme_response = {
        "theme_id": public_theme_pref['theme_id'],
        "mode": public_theme_pref['mode'],
        "definition": public_theme_definition,
    }

    # Enrich content with signed URLs so embedded images load without auth headers
    import copy
    from controllers.asset.signed_url import enrich_content_with_signed_urls
    enriched_content = enrich_content_with_signed_urls(
        copy.deepcopy(artifact.content or {}), expiry_seconds=3600
    )

    return PreviewArtifactResponse(
        kind="artifact",
        artifact={
            "id": str(artifact.id),
            "name": artifact.name,
            "type": artifact.type,
            "description": artifact.description,
            "content": enriched_content,
            "public_magic_id": str(artifact.public_magic_id) if artifact.public_magic_id else str(artifact.id),
        },
        public_theme=public_theme_response,
    )


@router.get("/{artifact_id}/composition", response_model=CompositionResponse)
async def get_composition(
    artifact_id: UUID,
    signed: bool = False,
    current_user: Optional[User] = Depends(require_auth),
    scope: Scope = Depends(get_scope),
    db: Session = Depends(get_db)
):
    """
    Resolve a composer artifact with all referenced sub-artifacts.

    Returns the composer artifact and its sections, with each section's
    referenced artifact fully resolved in a single batch query.

    Parent must be readable; referenced out-of-scope items are still returned
    (embed read exception) so editors can see and remove them.

    Pass signed=true for preview mode: nested asset references get time-bound
    signed URLs so images load even when assets live outside the caller's scope
    (same visual result as the public page).
    """
    artifact = controllers.artifact.get_artifact(db, artifact_id)

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found"
        )

    assert_can_read_artifact(db, scope, artifact)

    if artifact.type != "composer":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Artifact is not a composition"
        )

    result = controllers.artifact.resolve_composition(db, artifact, signed=signed)

    return CompositionResponse(
        composer=result["composer"],
        sections=[
            CompositionSectionResponse(
                artifact=s["item"],
                caption=s["caption"],
                artifact_id=s["artifact_id"],
            )
            for s in result["sections"]
        ],
    )
