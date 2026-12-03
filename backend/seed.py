"""Remplit la base avec des données de démonstration (organisations, utilisateurs,
transactions, revues). Usage : python seed.py [--reset]."""

import argparse
import asyncio
import hashlib
import math
import random
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, func, select

from app.config import settings
from app.database import AsyncSessionLocal, engine
from app.models import (
    ApiKey,
    BlocklistEntry,
    BlocklistType,
    Decision,
    Invitation,
    Organization,
    PlanType,
    Review,
    ReviewStatus,
    ReviewVerdict,
    RiskConfig,
    Transaction,
    User,
    UserRole,
)
from app.redis_client import close_redis, redis_client
from app.security import hash_api_key, hash_invitation_token, hash_password
from app.services.ai_service import ai_service
from app.services.decision_service import REASON_AI_SCORE, decide_from_score
from app.services.rules_service import RiskSettings, check_rules

MOT_DE_PASSE_DEMO = "Demo12345"
MOT_DE_PASSE_ADMIN = "Admin12345"

CLE_API_ATLAS = "fg_live_DEMO_atlas_0123456789abcdef0123"
CLE_API_MEDINA = "fg_live_DEMO_medina_0123456789abcdef01"
JETON_INVITATION_DEMO = "demo-invitation-atlas-2026"

IP_BLOQUEE = "203.0.113.7"
PAYS_BLOQUE = "KP"
CARTE_BLOQUEE = hashlib.sha256(b"carte-volee-demo").hexdigest()

NB_REVUES_EN_ATTENTE = 12

COMMENTAIRES_FRAUDE = [
    "Plusieurs achats en quelques minutes avec la même carte.",
    "Adresse de livraison jamais vue, montant inhabituel.",
    "Le titulaire de la carte conteste l'achat.",
    "Comportement incohérent avec l'historique du client.",
]
COMMENTAIRES_LEGITIME = [
    "Client habituel, adresse de livraison connue.",
    "Achat confirmé par téléphone avec le client.",
    "Montant élevé mais cohérent avec ses commandes passées.",
    "Fausse alerte : rien d'anormal dans le dossier.",
]


@dataclass
class TransactionDemo:
    """Une transaction synthétique, avant son enregistrement en base."""
    id: uuid.UUID
    external_id: str
    amount: Decimal
    features: dict
    ip_address: str | None
    card_hash: str | None
    country: str | None
    fraud_score: float | None
    decision: Decision
    reason: str
    latency_ms: float
    created_at: datetime
    est_fraude: bool


def generer_features(rng: random.Random, est_fraude: bool, est_suspect: bool) -> dict:
    """Fabrique les 30 variables d'une transaction (Time, V1..V28, Amount sera ajouté après)."""
    v = {f"V{i}": rng.gauss(0, 1) for i in range(1, 29)}

    intensite = 0.0
    if est_fraude:
        intensite = rng.uniform(0.7, 1.6)
    elif est_suspect:
        intensite = rng.uniform(0.7, 1.15)

    if intensite:
        v["V14"] -= 5.0 * intensite
        v["V12"] -= 5.0 * intensite
        v["V10"] -= 4.0 * intensite
        v["V17"] -= 4.0 * intensite
        v["V4"] += 3.0 * intensite
        v["V11"] += 3.0 * intensite

    return {k: round(x, 4) for k, x in v.items()}


async def generer_transactions(
    rng: random.Random,
    *,
    nombre: int,
    risque: RiskSettings,
    taux_fraude: float,
    taux_suspect: float,
    jours: int,
    prefixe: str,
    forcees: list[dict] | None = None,
) -> list[TransactionDemo]:
    """Génère "nombre" transactions réparties sur les "jours" derniers jours."""
    maintenant = datetime.now(timezone.utc)
    pays = ["MA", "MA", "MA", "MA", "FR", "FR", "ES", "DE", "US", "TR"]

    profils: list[dict] = []
    for _ in range(nombre):
        tirage = rng.random()
        profils.append({
            "est_fraude": tirage < taux_fraude,
            "est_suspect": taux_fraude <= tirage < taux_fraude + taux_suspect,
        })
    for cas in forcees or []:
        profils.append({"est_fraude": False, "est_suspect": False, **cas})

    resultat: list[TransactionDemo] = []
    for numero, profil in enumerate(profils, start=1):
        est_fraude = profil["est_fraude"]

        features = generer_features(rng, est_fraude, profil["est_suspect"])
        features["Time"] = float(rng.randint(0, 172_799))
        mu = 5.0 if est_fraude else 4.0
        montant = profil.get("montant") or min(rng.lognormvariate(mu, 0.9), 4000.0)
        features["Amount"] = round(float(montant), 2)
        montant_decimal = Decimal(str(features["Amount"])).quantize(Decimal("0.01"))

        ip = profil.get("ip") or f"41.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"
        carte = profil.get("carte") or hashlib.sha256(f"carte-{rng.randint(1, 600)}".encode()).hexdigest()
        code_pays = profil.get("pays") or rng.choice(pays)

        raison_regle = check_rules(risque, montant_decimal, ip, carte, code_pays)
        if raison_regle is not None:
            score, decision, raison = None, Decision.REJECTED, raison_regle
        else:
            score = await ai_service.predict(features)
            decision = decide_from_score(score, risque.review_threshold, risque.reject_threshold)
            raison = REASON_AI_SCORE

        latence = round(min(rng.lognormvariate(math.log(18), 0.45), 95.0), 2)

        resultat.append(TransactionDemo(
            id=uuid.uuid4(),
            external_id=f"{prefixe}-{numero:05d}",
            amount=montant_decimal,
            features=features,
            ip_address=ip,
            card_hash=carte,
            country=code_pays,
            fraud_score=score,
            decision=decision,
            reason=raison,
            latency_ms=latence,
            created_at=maintenant - timedelta(seconds=rng.uniform(60, jours * 86400)),
            est_fraude=est_fraude,
        ))

    resultat.sort(key=lambda t: t.created_at)
    return resultat


def creer_revues(
    rng: random.Random,
    transactions: list[TransactionDemo],
    organization_id: uuid.UUID,
    analystes: list[uuid.UUID],
) -> list[Review]:
    """Crée une revue pour chaque transaction classée MANUAL_REVIEW."""
    en_revue = [t for t in transactions if t.decision == Decision.MANUAL_REVIEW]
    limite_attente = max(0, len(en_revue) - NB_REVUES_EN_ATTENTE)
    revues: list[Review] = []

    for indice, t in enumerate(en_revue):
        arrivee = t.created_at + timedelta(seconds=rng.randint(1, 5))
        revue = Review(
            id=uuid.uuid4(),
            transaction_id=t.id,
            organization_id=organization_id,
            created_at=arrivee,
            status=ReviewStatus.PENDING,
            verdict=None, comment=None, reviewed_by=None, reviewed_at=None,
        )
        if indice < limite_attente:
            verdict_exact = ReviewVerdict.FRAUD if t.est_fraude else ReviewVerdict.LEGITIMATE
            if rng.random() < 0.06:
                verdict_exact = (
                    ReviewVerdict.LEGITIMATE if verdict_exact == ReviewVerdict.FRAUD
                    else ReviewVerdict.FRAUD
                )
            revue.status = ReviewStatus.DONE
            revue.verdict = verdict_exact
            revue.comment = rng.choice(
                COMMENTAIRES_FRAUDE if verdict_exact == ReviewVerdict.FRAUD else COMMENTAIRES_LEGITIME
            )
            revue.reviewed_by = rng.choice(analystes)
            revue.reviewed_at = arrivee + timedelta(minutes=rng.randint(5, 240))
        revues.append(revue)
    return revues


def convertir(t: TransactionDemo, organization_id: uuid.UUID) -> Transaction:
    """Transforme une transaction synthétique en ligne de la table 'transactions'."""
    return Transaction(
        id=t.id, organization_id=organization_id, external_id=t.external_id,
        amount=t.amount, features=t.features, ip_address=t.ip_address,
        card_hash=t.card_hash, country=t.country, fraud_score=t.fraud_score,
        decision=t.decision, decision_reason=t.reason, latency_ms=t.latency_ms,
        created_at=t.created_at,
    )


def resumer(nom: str, transactions: list[TransactionDemo], revues: list[Review]) -> None:
    """Affiche un résumé lisible des données générées pour une organisation."""
    def nb(d: Decision) -> int:
        return sum(1 for t in transactions if t.decision == d)
    tranchees = [r for r in revues if r.status == ReviewStatus.DONE]
    fraudes = sum(1 for r in tranchees if r.verdict == ReviewVerdict.FRAUD)
    print(f"  {nom} : {len(transactions)} transactions "
          f"(acceptées {nb(Decision.ACCEPTED)}, refusées {nb(Decision.REJECTED)}, "
          f"en revue {nb(Decision.MANUAL_REVIEW)})")
    print(f"    revues : {len(tranchees)} tranchées dont {fraudes} fraudes, "
          f"{len(revues) - len(tranchees)} en attente")


async def main(reset: bool) -> None:
    """Point d'entrée du script : vérifie la base, la remplit, affiche les identifiants."""
    ai_service.load()
    if ai_service.status == "unavailable":
        raise RuntimeError("Le modèle IA est indisponible; impossible de générer le seed.")

    rng = random.Random(42)

    async with AsyncSessionLocal() as db:
        nb_orgs = (await db.execute(select(func.count()).select_from(Organization))).scalar_one()
        nb_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
        if (nb_orgs or nb_users) and not reset:
            print("La base contient déjà des données. Relancez avec --reset pour tout effacer "
                  "et recréer la démo :  python seed.py --reset")
            return

        if reset:
            print("Suppression des données existantes...")
            await db.execute(delete(Organization))
            await db.execute(delete(User))
            await db.commit()
            await redis_client.flushdb()

        print("Création des données de démonstration...")
        hash_demo = await hash_password(MOT_DE_PASSE_DEMO)
        hash_admin = await hash_password(MOT_DE_PASSE_ADMIN)

        atlas = Organization(id=uuid.uuid4(), name="Boutique Atlas", plan=PlanType.PRO)
        medina = Organization(id=uuid.uuid4(), name="Café Médina", plan=PlanType.FREE)
        db.add_all([atlas, medina])
        await db.flush()

        def utilisateur(org, email, role, mdp=hash_demo) -> User:
            return User(id=uuid.uuid4(), organization_id=org.id if org else None,
                        email=email, hashed_password=mdp, role=role)

        super_admin = utilisateur(None, "admin@fraudguard.ma", UserRole.SUPER_ADMIN, hash_admin)
        atlas_owner = utilisateur(atlas, "owner@atlas.ma", UserRole.OWNER)
        atlas_admin = utilisateur(atlas, "risque@atlas.ma", UserRole.ADMIN)
        atlas_analyste = utilisateur(atlas, "analyste@atlas.ma", UserRole.MEMBER)
        atlas_analyste2 = utilisateur(atlas, "analyste2@atlas.ma", UserRole.MEMBER)
        medina_owner = utilisateur(medina, "owner@medina.ma", UserRole.OWNER)
        medina_analyste = utilisateur(medina, "analyste@medina.ma", UserRole.MEMBER)
        db.add_all([super_admin, atlas_owner, atlas_admin, atlas_analyste, atlas_analyste2,
                    medina_owner, medina_analyste])

        db.add(RiskConfig(
            organization_id=atlas.id, max_amount=Decimal("5000.00"),
            review_threshold=settings.FREE_REVIEW_THRESHOLD,
            reject_threshold=settings.FREE_REJECT_THRESHOLD,
            review_cost=Decimal("5.00"), false_reject_loss_ratio=0.10,
            webhook_url=None,
        ))
        db.add(RiskConfig(organization_id=medina.id))

        for org, cle, nom in [(atlas, CLE_API_ATLAS, "Boutique en ligne"),
                              (medina, CLE_API_MEDINA, "Caisse du café")]:
            db.add(ApiKey(id=uuid.uuid4(), organization_id=org.id, name=nom,
                          prefix=cle[:12], key_hash=hash_api_key(cle)))

        for type_entree, valeur in [(BlocklistType.IP, IP_BLOQUEE),
                                    (BlocklistType.COUNTRY, PAYS_BLOQUE),
                                    (BlocklistType.CARD, CARTE_BLOQUEE)]:
            db.add(BlocklistEntry(id=uuid.uuid4(), organization_id=atlas.id,
                                  entry_type=type_entree, value=valeur))

        db.add(Invitation(
            id=uuid.uuid4(), organization_id=atlas.id, email="nouveau@atlas.ma",
            role=UserRole.MEMBER, token_hash=hash_invitation_token(JETON_INVITATION_DEMO),
            expires_at=datetime.now(timezone.utc) + timedelta(days=2), accepted_at=None,
        ))
        await db.flush()

        risque_atlas = RiskSettings(
            review_threshold=settings.FREE_REVIEW_THRESHOLD,
            reject_threshold=settings.FREE_REJECT_THRESHOLD,
            max_amount=Decimal("5000.00"),
            blocked_ips=frozenset({IP_BLOQUEE}),
            blocked_cards=frozenset({CARTE_BLOQUEE}),
            blocked_countries=frozenset({PAYS_BLOQUE}),
        )
        cas_forces = (
            [{"montant": 7500.0}] * 3
            + [{"ip": IP_BLOQUEE}] * 2
            + [{"pays": PAYS_BLOQUE}] * 2
            + [{"carte": CARTE_BLOQUEE}]
        )
        tx_atlas = await generer_transactions(
            rng, nombre=2500, risque=risque_atlas, taux_fraude=0.05, taux_suspect=0.07,
            jours=14, prefixe="ATL", forcees=cas_forces,
        )

        risque_medina = RiskSettings(
            review_threshold=settings.FREE_REVIEW_THRESHOLD,
            reject_threshold=settings.FREE_REJECT_THRESHOLD,
            max_amount=None, blocked_ips=frozenset(),
            blocked_cards=frozenset(), blocked_countries=frozenset(),
        )
        tx_medina = await generer_transactions(
            rng, nombre=200, risque=risque_medina, taux_fraude=0.04, taux_suspect=0.06,
            jours=14, prefixe="MED",
        )

        db.add_all([convertir(t, atlas.id) for t in tx_atlas])
        db.add_all([convertir(t, medina.id) for t in tx_medina])
        await db.flush()

        revues_atlas = creer_revues(rng, tx_atlas, atlas.id, [atlas_analyste.id, atlas_analyste2.id])
        revues_medina = creer_revues(rng, tx_medina, medina.id, [medina_analyste.id])
        db.add_all(revues_atlas + revues_medina)

        await db.commit()

    print("\nDonnées créées :")
    resumer("Boutique Atlas (PRO)", tx_atlas, revues_atlas)
    resumer("Café Médina (GRATUIT)", tx_medina, revues_medina)

    print("\n" + "=" * 64)
    print("COMPTES DE DÉMONSTRATION")
    print("=" * 64)
    print(f"  Super-admin       admin@fraudguard.ma    / {MOT_DE_PASSE_ADMIN}")
    print(f"  Atlas Propriét.   owner@atlas.ma         / {MOT_DE_PASSE_DEMO}")
    print(f"  Atlas Resp.risque risque@atlas.ma        / {MOT_DE_PASSE_DEMO}")
    print(f"  Atlas Analyste    analyste@atlas.ma      / {MOT_DE_PASSE_DEMO}")
    print(f"  Médina Propriét.  owner@medina.ma        / {MOT_DE_PASSE_DEMO}")
    print(f"  Médina Analyste   analyste@medina.ma     / {MOT_DE_PASSE_DEMO}")
    print("\nCLÉS D'API (header X-API-Key)")
    print(f"  Atlas  (Pro)      {CLE_API_ATLAS}")
    print(f"  Médina (Gratuit)  {CLE_API_MEDINA}")
    print("\nÉLÉMENTS BLOQUÉS D'ATLAS")
    print(f"  IP {IP_BLOQUEE}  |  pays {PAYS_BLOQUE}  |  carte (hash) {CARTE_BLOQUEE[:16]}...")
    print(f"\nINVITATION EN ATTENTE  nouveau@atlas.ma  jeton : {JETON_INVITATION_DEMO}")
    print("=" * 64)


async def lancer(reset: bool) -> None:
    """Exécute main() puis ferme proprement les connexions."""
    try:
        await main(reset)
    finally:
        await close_redis()
        await engine.dispose()


if __name__ == "__main__":
    parseur = argparse.ArgumentParser(description="Remplit la base avec des données de démonstration.")
    parseur.add_argument("--reset", action="store_true",
                         help="efface toutes les données existantes avant de recréer la démo")
    asyncio.run(lancer(parseur.parse_args().reset))
