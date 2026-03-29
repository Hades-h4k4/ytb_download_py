import os
import socket
import threading
import time
import warnings
import logging

# 1. SILENCIAR WARNINGS (Esto quita el mensaje de urllib3/requests)
warnings.filterwarnings("ignore")
os.environ['PYTHONWARNINGS'] = 'ignore'

import yt_dlp
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer

# --- CONFIGURACIÓN ---
CARPETA_FTP = os.path.abspath("./downloads")
PUERTO_FTP = 2121
USUARIO = "iphone"
PASSWORD = "vlc"

# Variable para controlar si el iPhone ya se conectó
iphone_conectado = False

if not os.path.exists(CARPETA_FTP):
    os.makedirs(CARPETA_FTP)

def obtener_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('1.1.1.1', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

class MiManejadorFTP(FTPHandler):
    """Manejador personalizado para detectar cuando el iPhone entra."""
    def on_login(self, username):
        global iphone_conectado
        if not iphone_conectado:
            print(f"\n✨ ¡CONEXIÓN EXITOSA! El dispositivo '{username}' ha entrado.")
            iphone_conectado = True

def iniciar_servidor_ftp():
    # Silenciar los logs internos del servidor FTP para que no molesten
    logging.getLogger('pyftpdlib').setLevel(logging.ERROR)
    
    authorizer = DummyAuthorizer()
    authorizer.add_user(USUARIO, PASSWORD, CARPETA_FTP, perm='elradfmwMT')
    
    handler = MiManejadorFTP
    handler.authorizer = authorizer
    handler.use_unicode = True
    
    server = FTPServer(("0.0.0.0", PUERTO_FTP), handler)
    server.serve_forever()

if __name__ == "__main__":
    ip_actual = obtener_ip_local()
    
    print("\n" + "═"*45)
    print(" 📱 PASO 1: CONFIGURA TU IPHONE (VLC)")
    print(" " + "═"*45)
    print(f"  🌐 Servidor (IP): {ip_actual}")
    print(f"  🔌 Puerto:        {PUERTO_FTP}")
    print(f"  👤 Usuario:       {USUARIO}")
    print(f"  🔑 Contraseña:    {PASSWORD}")
    print(" " + "─"*43)
    print("  ⚠️  EL PROGRAMA ESTÁ ESPERANDO AL IPHONE...")
    print("  (Abre VLC -> Red -> Conectarse a servidor FTP)")
    print(" " + "═"*45)

    # Iniciar servidor
    threading.Thread(target=iniciar_servidor_ftp, daemon=True).start()

    # BLOQUEO: No pasar de aquí hasta que iphone_conectado sea True
    try:
        while not iphone_conectado:
            time.sleep(0.5)
        
        print("\n✅ Acceso concedido. Ahora puedes descargar música.")

        # BUCLE DE DESCARGAS
        while True:
            link = input("\n🔗 Introduce link de YT Music (o 'exit'): ")
            if link.lower() == 'exit':
                break
            
            link_limpio = link.replace("music.youtube.com", "www.youtube.com")
            
            options = {
                'format': 'bestaudio/best',
                'noplaylist': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '320',
                }],
                'outtmpl': f'{CARPETA_FTP}/%(title)s.%(ext)s',
            }

            try:
                with yt_dlp.YoutubeDL(options) as ydl:
                    ydl.download([link_limpio])
                print(f"🎵 ¡Descarga lista! Aparecerá en tu iPhone en unos segundos.")
            except Exception as e:
                print(f"❌ Error: {e}")
                
    except KeyboardInterrupt:
        print("\nSaliendo...")