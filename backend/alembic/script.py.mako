## Modèle (template) utilisé par Alembic pour écrire chaque nouveau fichier
## de migration. Les lignes commençant par "##" sont des commentaires Mako :
## elles n'apparaissent pas dans les fichiers générés.
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# Identifiants de révision (le chaînage des migrations entre elles)
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    """Applique la migration (crée/modifie des tables)."""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Annule la migration (revient à l'état précédent)."""
    ${downgrades if downgrades else "pass"}
