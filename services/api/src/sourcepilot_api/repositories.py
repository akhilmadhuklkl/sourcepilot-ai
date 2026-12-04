from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from sourcepilot_api.database import Conversation, Document, Message, User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email.lower().strip()))

    def create(self, email: str, password_hash: str) -> User:
        user = User(id=str(uuid4()), email=email.lower().strip(), password_hash=password_hash)
        self.session.add(user)
        self.session.commit()
        return user


class DocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_workspace(self, workspace_id: str) -> list[Document]:
        return list(self.session.scalars(select(Document).where(Document.workspace_id == workspace_id).order_by(Document.created_at.desc())))

    def exists(self, document_id: str, workspace_id: str) -> bool:
        return self.session.scalar(select(Document.id).where(Document.id == document_id, Document.workspace_id == workspace_id)) is not None

    def create(self, workspace_id: str, filename: str, page_count: int, chunk_count: int, status: str = "ready", document_id: str | None = None) -> Document:
        document = Document(id=document_id or str(uuid4()), workspace_id=workspace_id, filename=filename, page_count=page_count, chunk_count=chunk_count, status=status)
        self.session.add(document)
        self.session.commit()
        return document

    def delete(self, document_id: str, workspace_id: str) -> bool:
        document = self.session.scalar(select(Document).where(Document.id == document_id, Document.workspace_id == workspace_id))
        if document is None:
            return False
        self.session.delete(document)
        self.session.commit()
        return True


class ConversationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_workspace(self, workspace_id: str) -> list[Conversation]:
        return list(self.session.scalars(select(Conversation).where(Conversation.workspace_id == workspace_id).order_by(Conversation.updated_at.desc())))

    def create(self, workspace_id: str, title: str) -> Conversation:
        conversation = Conversation(id=str(uuid4()), workspace_id=workspace_id, title=title, updated_at=datetime.now(UTC))
        self.session.add(conversation)
        self.session.commit()
        return conversation

    def add_message(self, conversation: Conversation, question: str, answer: str) -> Message:
        message = Message(id=str(uuid4()), conversation=conversation, question=question, answer=answer)
        conversation.updated_at = datetime.now(UTC)
        self.session.add(message)
        self.session.commit()
        return message
