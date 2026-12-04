from fastapi import FastAPI,UploadFile,Form,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import shutil,uuid
from database import get_connection
import os


app = FastAPI()
app.mount("/files",StaticFiles(directory="upload"),name="files")


origin = [
    "http://localhost:5173",
    "https://localhost:5174"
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
        category,
        file_url AS "fileURL"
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

    docName = uuid.uuid4()
    file_path = "./upload/"+str(docName)+".pdf"
    file_url = f"http://127.0.0.1:8000/files/{docName}.pdf"

    try:
        with open(file_path,"wb") as f:
            shutil.copyfileobj(file.file,f)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO materials (id,title,course_code,category,file_url)
        VALUES(%s,%s,%s,%s,%s)
    """,(docName,title,courseCode,categoryID,file_url))
        conn.commit()

        return {"message": "Upload success"}

    except Exception as e:
        print({"Unexpected error:": str(e)})
        if conn is not None:
            conn.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)
    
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
    file_path=f"./upload/{id}.pdf"

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="File doesn't exist"
        )

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT title
            FROM materials
            WHERE id=%s
        """,(id,))
        material = cur.fetchone()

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

    if material is None:
        raise HTTPException(
            status_code=404,
            detail="Material not found"
        )


    return FileResponse(
    path=file_path,
    filename=f"{material['title']}.pdf",
    content_disposition_type="attachment"
)
