"""Routes /reviews : file de revue manuelle et décision des analystes."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_org_member
from app.models import Organization, Review, ReviewStatus, Transaction, User
from app.schemas.review import ReviewDecision, ReviewListResponse, ReviewResponse
from app.services.webhook_service import (
    attempt_delivery,
    build_review_payload,
    create_delivery,
)

router = APIRouter(prefix="/reviews", tags=["Revue manuelle"])


def _construire_reponse(review: Review, transaction: Transaction) -> ReviewResponse:
    """Assemble le dossier complet (revue + transaction) renvoyé à l'analyste."""
    return ReviewResponse(
        review_id=review.id,
        status=review.status,
        created_at=review.created_at,
        transaction_id=transaction.id,
        external_id=transaction.external_id,
        amount=float(transaction.amount),
        fraud_score=transaction.fraud_score,
        decision_reason=transaction.decision_reason,
        ip_address=transaction.ip_address,
        card_hash=transaction.card_hash,
        country=transaction.country,
        verdict=review.verdict,
        comment=review.comment,
        reviewed_by=review.reviewed_by,
        reviewed_at=review.reviewed_at,
    )


@router.get("", response_model=ReviewListResponse, summary="Lister les dossiers de revue")
async def lister_revues(
    statut: ReviewStatus = Query(
        default=ReviewStatus.PENDING,
        alias="status",
        description="PENDING = dossiers à traiter (par défaut), DONE = dossiers déjà tranchés.",
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Nombre de dossiers par page."),
    offset: int = Query(default=0, ge=0, description="Nombre de dossiers à sauter."),
    acteur: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_db),
) -> ReviewListResponse:
    """Liste les dossiers de revue de l'organisation, par pages."""
    filtre = [
        Review.organization_id == acteur.organization_id,
        Review.status == statut,
    ]

    resultat = await db.execute(select(func.count()).select_from(Review).where(*filtre))
    total = resultat.scalar_one()

    ordre = Review.created_at.asc() if statut == ReviewStatus.PENDING else Review.reviewed_at.desc()

    resultat = await db.execute(
        select(Review, Transaction)
        .join(Transaction, Transaction.id == Review.transaction_id)
        .where(*filtre, Transaction.organization_id == acteur.organization_id)
        .order_by(ordre)
        .limit(limit)
        .offset(offset)
    )
    elements = [_construire_reponse(review, transaction) for review, transaction in resultat.all()]

    return ReviewListResponse(items=elements, total=total, limit=limit, offset=offset)


@router.post(
    "/{review_id}/decision",
    response_model=ReviewResponse,
    summary="Trancher un dossier (LEGITIMATE ou FRAUD)",
)
async def trancher_revue(
    review_id: uuid.UUID,
    data: ReviewDecision,
    background_tasks: BackgroundTasks,
    acteur: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_db),
) -> ReviewResponse:
    """L'analyste rend son verdict sur un dossier."""
    resultat = await db.execute(
        select(Review)
        .where(Review.id == review_id, Review.organization_id == acteur.organization_id)
        .with_for_update()
    )
    review = resultat.scalar_one_or_none()
    if review is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Dossier de revue introuvable.")
    if review.status == ReviewStatus.DONE:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce dossier a déjà été tranché.")

    resultat = await db.execute(
        select(Transaction).where(
            Transaction.id == review.transaction_id,
            Transaction.organization_id == acteur.organization_id,
        )
    )
    transaction = resultat.scalar_one()

    maintenant = datetime.now(timezone.utc)
    review.status = ReviewStatus.DONE
    review.verdict = data.verdict
    review.comment = data.comment
    review.reviewed_by = acteur.id
    review.reviewed_at = maintenant

    resultat = await db.execute(
        select(Organization.plan).where(Organization.id == acteur.organization_id)
    )
    plan = resultat.scalar_one()

    contenu = build_review_payload(
        review_id=review.id,
        transaction_id=transaction.id,
        external_id=transaction.external_id,
        verdict=data.verdict.value,
        comment=data.comment,
        reviewed_at=maintenant,
        fraud_score=transaction.fraud_score,
    )
    livraison_id = await create_delivery(db, acteur.organization_id, plan, contenu)

    await db.commit()

    if livraison_id is not None:
        background_tasks.add_task(attempt_delivery, livraison_id)

    return _construire_reponse(review, transaction)
