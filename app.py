from flask import Flask, request, jsonify, render_template
import traceback
import threading
import pystray
from PIL import Image, ImageDraw
import subprocess
import time
from pywinauto import Application

app = Flask(__name__)

current_mode = 'Desligado'
tray_icon = None

def click_armoury_crate(mode_name):
    try:
        # Abre ou traz o Armoury Crate para a frente
        subprocess.Popen('explorer shell:AppsFolder\\B9ECED6F.ArmouryCrate_qmba6cd70vzyy!App')
        time.sleep(3) # Tempo GARANTIDO para a janela do UWP abrir
        
        # Conecta à janela
        app_ac = Application(backend="uia").connect(title_re=".*Armoury Crate.*", timeout=10)
        dlg = app_ac.top_window()
        dlg.set_focus()
        time.sleep(1) # Tempo GARANTIDO para a UI renderizar na tela
        
        # Clica na aba 'Efeitos Aura'
        try:
            tab_efeitos = dlg.child_window(title="Efeitos Aura", control_type="TabItem")
            if tab_efeitos.exists(timeout=2):
                tab_efeitos.click_input()
                time.sleep(1.5) # Espera carregar os botões de cor
        except Exception as e:
            pass # Continua se já estiver na aba
        
        # Procura o botão baseado no modo
        btn = None
        if mode_name == 'Arco-íris':
            btn = dlg.child_window(auto_id="RainbowBtn", control_type="RadioButton")
        elif mode_name == 'Desligado':
            btn = dlg.child_window(auto_id="DarkBtn", control_type="RadioButton")
        
        if btn and btn.exists(timeout=3):
            btn.click_input()
            time.sleep(0.5)
            dlg.close() # Fecha em vez de minimizar
            return True, "Sucesso"
        else:
            dlg.close()
            return False, f"Botão {mode_name} não encontrado."
    except Exception as e:
        return False, str(e)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/toggle', methods=['POST'])
def toggle():
    global current_mode, tray_icon
    data = request.json
    action = data.get('action')
    
    try:
        if action == 'desligar':
            success, msg = click_armoury_crate('Desligado')
            if success:
                current_mode = 'Desligado'
                update_tray_icon()
                return jsonify({"success": True, "state": "desligado"})
            return jsonify({"error": msg}), 400
                
        elif action == 'ligar':
            success, msg = click_armoury_crate('Arco-íris')
            if success:
                current_mode = 'Arco-íris'
                update_tray_icon()
                return jsonify({"success": True, "state": "ligado"})
            return jsonify({"error": msg}), 400
            
        return jsonify({"error": "Ação inválida"}), 400
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@app.route('/api/display', methods=['POST'])
def switch_display():
    data = request.json
    action = data.get('action')
    try:
        if action == 'monitor':
            subprocess.run(['DisplaySwitch.exe', '/internal'], check=True)
            return jsonify({"success": True, "state": "monitor"})
        elif action == 'tv':
            subprocess.run(['DisplaySwitch.exe', '/external'], check=True)
            return jsonify({"success": True, "state": "tv"})
        return jsonify({"error": "Ação inválida"}), 400
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

def run_flask():
    print("Iniciando servidor na porta 5000...")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def quit_app(icon, item):
    icon.stop()
    import os
    os._exit(0)

def create_icon_image(mode):
    image = Image.new('RGBA', (64, 64), (255, 255, 255, 0))
    dc = ImageDraw.Draw(image)
    
    # Cores baseadas no modo
    if mode == 'Arco-íris':
        c1, c2, c3, c4 = (255, 0, 60), (0, 255, 255), (50, 255, 50), (255, 200, 0)
        frame_color = (60, 60, 60)
    else:
        gray = (70, 70, 70)
        c1, c2, c3, c4 = gray, gray, gray, gray
        frame_color = (40, 40, 40)

    # Borda externa da fan (quadrado arredondado)
    dc.rounded_rectangle((2, 2, 62, 62), radius=8, outline=frame_color, width=4)
    # Círculo interno da moldura
    dc.ellipse((6, 6, 58, 58), outline=frame_color, width=2)
    
    # Hélices (Blades) - Fatias de pizza
    # Direita
    dc.pieslice((8, 8, 56, 56), start=340, end=20, fill=c1)
    # Baixo
    dc.pieslice((8, 8, 56, 56), start=70, end=110, fill=c2)
    # Esquerda
    dc.pieslice((8, 8, 56, 56), start=160, end=200, fill=c3)
    # Cima
    dc.pieslice((8, 8, 56, 56), start=250, end=290, fill=c4)
    
    # Motor central (Hub)
    dc.ellipse((22, 22, 42, 42), fill=(30, 30, 30))
    dc.ellipse((26, 26, 38, 38), fill=(50, 50, 50))

    return image

def update_tray_icon():
    global tray_icon, current_mode
    if tray_icon:
        tray_icon.icon = create_icon_image(current_mode)
        tray_icon.title = f"Controle RGB: {current_mode}"

def setup_tray():
    global tray_icon
    def get_status_text(item):
        return f"Status: {current_mode}"
    menu = pystray.Menu(
        pystray.MenuItem(get_status_text, lambda: None, enabled=False),
        pystray.MenuItem("Sair", quit_app)
    )
    tray_icon = pystray.Icon("RGBControl", create_icon_image(current_mode), f"Controle RGB: {current_mode}", menu)
    tray_icon.run()

if __name__ == '__main__':
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    setup_tray()
