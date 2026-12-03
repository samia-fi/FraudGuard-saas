"""Routes de consultation des transactions d'une organisation."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_org_member
from app.models import Transaction, User
from app.schemas.transaction import TransactionListItem, TransactionListResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=TransactionListResponse, summary="Lister les transactions")
async def lister_transactions(
    limit: int = Query(default=20, ge=1, le=100, description="Nombre de transactions par page."),
    offset: int = Query(default=0, ge=0, description="Nombre de transactions à sauter."),
    acteur: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_db),
) -> TransactionListResponse:
    """Retourne une page des transactions de l'organisation de l'utilisateur connecté."""
    filtre = Transaction.organization_id == acteur.organization_id

    total = await db.scalar(
        select(func.count()).select_from(Transaction).where(filtre)
    )
    resultat = await db.execute(
        select(Transaction)
        .where(filtre)
        .order_by(Transaction.created_at.desc(), Transaction.id.desc())
        .limit(limit)
        .offset(offset)
    )

    return TransactionListResponse(
        items=[TransactionListItem.model_validate(transaction) for transaction in resultat.scalars()],
        total=total or 0,
        limit=limit,
        offset=offset,
    )
