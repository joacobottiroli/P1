from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google import genai
import os
from dotenv import load_dotenv
import base64
load_dotenv()

def autentificar():
    creds = None
    if os.path.exists('token.json'):
        creds=Credentials.from_authorized_user_file('token.json',scopes)
    if not creds or not creds.valid:
        if creds and creds.expired:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', scopes)
            creds = flow.run_local_server(port=0)
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
    return creds

def obtenerMails():
    lIdMensajes = gmail_service.users().messages().list(userId='me',maxResults=5,q="is:unread").execute()
    lIdMensajes = lIdMensajes.get('messages')
    listaIds = []
    for i in lIdMensajes:
        listaIds.append(i.get('id'))
    print(listaIds)
    mensajesCont=[]
    
    for i in listaIds:
        cont=gmail_service.users().messages().get(userId='me', id=i).execute()
        cont=cont.get('payload')
        if cont.get('parts') is not None: 
            cont=cont.get('parts')
            tempList=[]
            for k in range(len(cont)):
                if cont[k].get('mimeType')=='text/plain':
                    tempVar=cont[k].get('body').get('data')
                    tempVar=base64.urlsafe_b64decode(tempVar)
                    tempVar=tempVar.decode('utf-8')
                    tempList.append(tempVar)

            mensajesCont.append(tempList)
        elif cont.get('mimeType')=='text/plain':   
            cont=cont.get('body').get('data')
            cont=base64.urlsafe_b64decode(cont)
            cont=cont.decode('utf-8')
            mensajesCont.append(cont)

            
    return mensajesCont

def resumir(texto):
    respuesta= cliente.models.generate_content(
        model='gemini-2.5-flash',
        contents=f'Resumi el siguiente contenido de un mail:\n {texto}'
    )
    return respuesta.text



scopes=['https://www.googleapis.com/auth/gmail.readonly']
creds = autentificar()
gmail_service = build('gmail','v1', credentials=creds)
mailsLista=obtenerMails()
apiK=os.getenv('GEMINI_API_KEY')
cliente=genai.Client(api_key=apiK)
for i in mailsLista:
    resumen=resumir(i)
    print(resumen)


        


