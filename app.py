from flask import Flask, request, jsonify, render_template
import traceback
import threading
import pystray
from PIL import Image, ImageDraw
import subprocess
import time

app = Flask(__name__)

current_mode = 'Desligado'
tray_icon = None
_pywinauto_app = None
_pywinauto_lock = threading.Lock()

def get_pywinauto_app():
    global _pywinauto_app
    if _pywinauto_app is None:
        with _pywinauto_lock:
            if _pywinauto_app is None:
                from pywinauto import Application
                _pywinauto_app = Application
    return _pywinauto_app

def preload_pywinauto():
    """Pré-carrega o pywinauto em segundo plano para não atrasar a inicialização inicial."""
    try:
        get_pywinauto_app()
    except Exception as e:
        print(f"Aviso no pré-carregamento do pywinauto: {e}")

def click_armoury_crate(mode_name):
    try:
        Application = get_pywinauto_app()
        app_ac = None
        dlg = None
        
        # 1. Tenta conectar imediatamente caso o Armoury Crate já esteja aberto
        try:
            app_ac = Application(backend="uia").connect(title_re=".*Armoury Crate.*", timeout=0.5)
            dlg = app_ac.top_window()
            if not dlg.exists():
                dlg = None
        except Exception:
            dlg = None
            
        # 2. Se não estiver aberto, abre e faz polling dinâmico rápido
        if dlg is None:
            subprocess.Popen('explorer shell:AppsFolder\\B9ECED6F.ArmouryCrate_qmba6cd70vzyy!App')
            start_wait = time.time()
            while time.time() - start_wait < 8:
                try:
                    app_ac = Application(backend="uia").connect(title_re=".*Armoury Crate.*", timeout=0.4)
                    dlg = app_ac.top_window()
                    if dlg.exists():
                        break
                except Exception:
                    time.sleep(0.2)
        
        if not dlg:
            return False, "Janela do Armoury Crate não encontrada."
            
        dlg.set_focus()
        
        # 3. Clica na aba 'Efeitos Aura' se existir
        try:
            tab_efeitos = dlg.child_window(title="Efeitos Aura", control_type="TabItem")
            if tab_efeitos.exists(timeout=0.6):
                tab_efeitos.click_input()
        except Exception:
            pass
        
        # 4. Procura o botão baseado no modo
        btn = None
        if mode_name == 'Arco-íris':
            btn = dlg.child_window(auto_id="RainbowBtn", control_type="RadioButton")
        elif mode_name == 'Desligado':
            btn = dlg.child_window(auto_id="DarkBtn", control_type="RadioButton")
        
        # Espera ativa e rápida pelo botão (evita sleeps cegos desnecessários)
        found = False
        start_btn = time.time()
        while time.time() - start_btn < 3.5:
            if btn and btn.exists(timeout=0.3):
                found = True
                break
            time.sleep(0.15)
            
        if found:
            btn.click_input()
            time.sleep(0.3)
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
    # 1. Inicia o Flask em background imediatamente
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # 2. Pré-carrega o pywinauto em background para não travar a inicialização
    preload_thread = threading.Thread(target=preload_pywinauto, daemon=True)
    preload_thread.start()
    
    # 3. Abre o ícone na bandeja instantaneamente
    setup_tray()
