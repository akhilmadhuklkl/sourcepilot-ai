from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from sourcepilot_api.database import Base
from sourcepilot_api.repositories import ConversationRepository, DocumentRepository


def test_document_and_conversation_repositories() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        document = DocumentRepository(session).create("workspace-a", "policy.pdf", 4, 2)
        assert DocumentRepository(session).list_for_workspace("workspace-a")[0].id == document.id
        preserved = DocumentRepository(session).create("workspace-a", "source.pdf", 1, 1, document_id="source-document-id")
        assert preserved.id == "source-document-id"
        conversation = ConversationRepository(session).create("workspace-a", "Policy question")
        ConversationRepository(session).add_message(conversation, "How many days?", "18 days")
        assert len(ConversationRepository(session).list_for_workspace("workspace-a")[0].messages) == 1
