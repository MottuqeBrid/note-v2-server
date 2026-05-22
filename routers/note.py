from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from models.notes_model import Note
from config.db_postSQL import connect_db
from config.jwt import verify_token
import json

router = APIRouter()


@router.get("/notes")
def get_notes(request: Request):
    token = (
        request.headers.get("Authorization").replace("Bearer ", "")
        if request.headers.get("Authorization")
        else None
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    decoded_payload = verify_token(token)
    user_id = decoded_payload["user_id"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM notes WHERE user_id = %s",
        (user_id,),
    )
    notes = cursor.fetchall()
    return {"notes": notes, "user_id": user_id, "message": "Notes fetched successfully"}


@router.post("/note")
def create_note(note: Note, request: Request):
    try:
        token = (
            request.headers.get("Authorization").replace("Bearer ", "")
            if request.headers.get("Authorization")
            else None
        )
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
            )

        decoded_payload = verify_token(token)
        user_id = decoded_payload["user_id"]
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notes (title, text, created_at, updated_at, code, images, tags, files, is_pinned, is_archived, is_trashed, user_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                note.title,
                note.text,
                note.created_at,
                note.updated_at,
                json.dumps(note.code.dict()) if note.code else None,
                json.dumps(note.images) if note.images else None,
                note.tags,
                json.dumps(note.files) if note.files else None,
                note.is_pinned,
                note.is_archived,
                note.is_trashed,
                user_id,
            ),
        )
        conn.commit()

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )

    finally:
        conn.close()
    return {"message": "Note created successfully"}


@router.patch("/note/{id}")
def update_note(id: int, note: Note, request: Request, action: str = "update"):
    try:
        token = (
            request.headers.get("Authorization").replace("Bearer ", "")
            if request.headers.get("Authorization")
            else None
        )
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
            )

        decoded_payload = verify_token(token)
        user_id = decoded_payload["user_id"]
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

        conn = connect_db()
        cursor = conn.cursor()

        if action == "update":
            cursor.execute(
                "UPDATE notes SET title = %s, text = %s, updated_at = %s, code = %s, images = %s, tags = %s, files = %s, is_pinned = %s, is_archived = %s, is_trashed = %s WHERE id = %s AND user_id = %s",
                (
                    note.title,
                    note.text,
                    note.updated_at,
                    json.dumps(note.code.dict()) if note.code else None,
                    json.dumps(note.images) if note.images else None,
                    note.tags,
                    json.dumps(note.files) if note.files else None,
                    note.is_pinned,
                    note.is_archived,
                    note.is_trashed,
                    id,
                    user_id,
                ),
            )
            conn.commit()

        elif action == "archive":
            cursor.execute(
                "UPDATE notes SET is_trashed = TRUE WHERE id = %s AND user_id = %s",
                (id, user_id),
            )
            conn.commit()

        elif action == "unarchive":
            cursor.execute(
                "UPDATE notes SET is_trashed = FALSE WHERE id = %s AND user_id = %s",
                (id, user_id),
            )
            conn.commit()

        elif action == "delete":
            cursor.execute(
                "DELETE FROM notes WHERE id = %s AND user_id = %s", (id, user_id)
            )
            conn.commit()
        elif action == "pin":
            cursor.execute(
                "UPDATE notes SET is_pinned = TRUE WHERE id = %s AND user_id = %s",
                (id, user_id),
            )
            conn.commit()
        elif action == "unpin":
            cursor.execute(
                "UPDATE notes SET is_pinned = FALSE WHERE id = %s AND user_id = %s",
                (id, user_id),
            )
            conn.commit()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid action"
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )

    finally:
        conn.close()
    return {"message": "Note updated successfully"}
