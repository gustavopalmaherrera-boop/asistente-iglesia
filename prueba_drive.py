from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
ARCHIVO_CREDENCIALES = 'credentials.json' 

def probar_conexion():
    print("Intentando conectar con Google Drive...")
    try:
        creds = Credentials.from_service_account_file(
            ARCHIVO_CREDENCIALES, scopes=SCOPES)
        servicio = build('drive', 'v3', credentials=creds)
        resultados = servicio.files().list(
            pageSize=5, 
            fields="nextPageToken, files(id, name)"
        ).execute()
        
        archivos = resultados.get('files', [])

        if not archivos:
            print("[OK] Conexión exitosa, pero el bot no ve ningún archivo. ¿Compartiste la carpeta en Drive?")
        else:
            print("[OK] ¡Conexión EXITOSA! El bot ya puede ver estos archivos:")
            for archivo in archivos:
                print(f"- {archivo['name']}")
                
    except Exception as e:
        print(f"[ERROR] Hubo un error al conectar: {e}")

if __name__ == '__main__':
    probar_conexion()
