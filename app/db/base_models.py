"""
IMPORTANTE:
Todo nuevo modelo que deba ser migrado por Alembic
debe ser importado en este archivo.

Si no está aquí, Alembic no lo verá.
"""

from app.models.core_document import CoreDocument  # noqa
from app.models.document_version import DocumentVersion  # noqa
