from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from langchain_community.document_loaders import PyPDFLoader, UnstructuredPowerPointLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
import os
os.environ["TQDM_DISABLE"] = "1"
import tempfile

# Configuración
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
FOLDER_ID = '1wQISZI5GWzfxCS_kSihZb3NmOjPPPq0U'
DB_PATH = "./chroma_db"

def obtener_servicio():
    creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPES)
    return build('drive', 'v3', credentials=creds)

def buscar_recursivamente(servicio, folder_id, documentos=[]):
    query = f"'{folder_id}' in parents and (mimeType='application/pdf' or mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation' or mimeType='application/vnd.google-apps.folder')"
    results = servicio.files().list(q=query, fields="files(id, name, mimeType)").execute()
    
    for item in results.get('files', []):
        if item['mimeType'] == 'application/vnd.google-apps.folder':
            buscar_recursivamente(servicio, item['id'], documentos)
        else:
            documentos.append(item)
    return documentos

def procesar():
    servicio = obtener_servicio()
    print("Buscando archivos...")
    archivos = buscar_recursivamente(servicio, FOLDER_ID)
    
    docs_cargados = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    
    for archivo in archivos:
        print(f"Procesando: {archivo['name']}")
        request = servicio.files().get_media(fileId=archivo['id'])
        file_path = os.path.join(tempfile.gettempdir(), archivo['name'])
        
        with open(file_path, "wb") as f:
            f.write(request.execute())
            
        try:
            if archivo['mimeType'] == 'application/pdf':
                loader = PyPDFLoader(file_path)
            else:
                loader = UnstructuredPowerPointLoader(file_path)
            docs_cargados.extend(loader.load())
        except Exception as e:
            print(f"Error leyendo {archivo['name']}: {e}")

    splits = text_splitter.split_documents(docs_cargados)
    embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': False}
)
    Chroma.from_documents(splits, embeddings, persist_directory=DB_PATH)
    print("¡Base de datos creada exitosamente!")

if __name__ == '__main__':
    procesar()
