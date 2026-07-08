from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List
from database import Base, engine, get_db
from model import DocumentModel
from schema import DocumentCreate, DocumentResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/documents", response_model=List[DocumentResponse], status_code=status.HTTP_200_OK)
def get_all_documents(db: Session = Depends(get_db)):
    documents = db.query(DocumentModel).all()
    return documents


@app.post("/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(doc_in: DocumentCreate, db: Session = Depends(get_db)):
    new_doc = DocumentModel(
        title=doc_in.title,
        subject=doc_in.subject,
        document_type=doc_in.document_type,
        file_url=doc_in.file_url
    )

    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    return new_doc


@app.delete("/documents/{document_id}", status_code=status.HTTP_200_OK)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    find_doc = db.query(DocumentModel).filter(
        DocumentModel.id == document_id).first()

    if not find_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy tài liệu với ID {document_id}"
        )

    db.delete(find_doc)
    db.commit()

    return {"message": "Xóa tài liệu thành công"}