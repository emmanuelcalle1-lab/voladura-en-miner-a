import urllib.request
import re
import os
import urllib.parse

base_url = "https://ricaucay-code.github.io/structiar-mina/app/pro/"
index_url = base_url + "index.html"
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

os.makedirs("voladura-pro/original_src", exist_ok=True)
os.makedirs("voladura-pro/original_src/vendor", exist_ok=True)

try:
    req = urllib.request.Request(index_url, headers=headers)
    with urllib.request.urlopen(req) as response:
        html = response.read().decode('utf-8')

    with open("voladura-pro/original_src/index.html", "w", encoding="utf-8") as f:
        f.write(html)

    # Encontrar todos los .js
    scripts = re.findall(r'src="([^"]+\.js[^"]*)"', html)
    
    for s in scripts:
        full_url = urllib.parse.urljoin(index_url, s)
        parsed_path = urllib.parse.urlparse(s).path
        filename = os.path.basename(parsed_path)
        
        # Guardar en estructura adecuada
        dest_dir = "voladura-pro/original_src"
        if "../vendor" in s:
            dest_dir = "voladura-pro/original_src/vendor"
            os.makedirs(dest_dir, exist_ok=True)
            
        dest_path = os.path.join(dest_dir, filename)
        
        try:
            req_s = urllib.request.Request(full_url, headers=headers)
            with urllib.request.urlopen(req_s) as resp_s:
                code_content = resp_s.read().decode('utf-8')
            with open(dest_path, "w", encoding="utf-8") as f_code:
                f_code.write(code_content)
            print(f"Descargado: {filename} -> {dest_path}")
        except Exception as ex:
            print(f"No se pudo descargar {s}: {ex}")

    print("¡Descarga de motores JS completada con éxito!")

except Exception as e:
    print(f"Error general: {e}")
