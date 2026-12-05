from fastapi import FastAPI,UploadFile,Form,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import uuid
from database import get_connection
from storage import upload_file,generate_file_url,delete_file



app = FastAPI()

origin = [
    "http://localhost:5173",
    "https://localhost:5174",
    "https://nitc-stack.pages.dev"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origin,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]

)

@app.get("/materials")
def sendMaterial():
    conn = None
    cur = None

    try:
        conn = get_connection()
        
        cur = conn.cursor()
        
        cur.execute("""
        SELECT 
        id,
        title,
        course_code AS "courseCode",
        category
        FROM materials
        """)
        material = cur.fetchall()

    except Exception as e:
        print({"Unexpected error:": str(e)})
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve materials"
        )

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

    return material

@app.post("/upload")
def uploadFile(
        file: UploadFile,
        title: str = Form(),
        courseCode: str= Form(...),
        categoryID: str= Form(...),
    ):

    if title.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Invalid title"
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Uploaded file is not a PDF"
        )

    if file.size is not None and file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Uploaded file is too large"
        )

    conn = None
    cur = None
    uploaded = False

    docName = uuid.uuid4()

    try:
        upload_file(file,docName)
        uploaded = True


        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO materials (id,title,course_code,category)
        VALUES(%s,%s,%s,%s)
    """,(docName,title,courseCode,categoryID))
        conn.commit()

        return {"message": "Upload success"}

    except Exception as e:
        print({"Unexpected error:": str(e)})
        if conn is not None:
            conn.rollback()

        if uploaded:
            try:
                delete_file(docName)
            except Exception as cleanup_error:
                print("Cleanup failed:", str(cleanup_error))
    
        raise HTTPException(
            status_code=500,
            detail="Unable to upload material"
        )

    finally:   
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


@app.get("/download/{id}")
def downloadFile(id : uuid.UUID):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT title,id
            FROM materials
            WHERE id=%s
        """,(id,))
        material = cur.fetchone()

        url =   generate_file_url(material,"attachment")
        return RedirectResponse(url=url)


    except Exception as e:
        print({"Unexpected error:": str(e)})

        raise HTTPException(
            status_code=500,
            detail="File doesnt found in server"
        )
    
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


@app.get("/view/{id}")
def viewFile(id : uuid.UUID):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT title,id
            FROM materials
            WHERE id=%s
        """,(id,))
        material = cur.fetchone()
        url = generate_file_url(material,"inline")
        return RedirectResponse(url=url)

    except Exception as e:
        print({"Unexpected error:": str(e)})

        raise HTTPException(
            status_code=500,
            detail="File doesnt found in server"
        )
    
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
