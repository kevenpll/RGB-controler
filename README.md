# RGB Control & Display Switcher

Este é um projeto em Python com interface web Flask e ícone na bandeja do sistema (System Tray) para automatizar e facilitar o controle de iluminação RGB (através do ASUS Armoury Crate) e a alternância de exibição de vídeo (entre monitor e TV no Windows).

## 🚀 Funcionalidades

- **Controle RGB (Armoury Crate):** Liga (modo Arco-íris) ou Desliga (modo Escuro) os LEDs RGB integrando-se via automação (`pywinauto`) com o aplicativo Armoury Crate.
- **Alternador de Telas (Display Switch):** Permite alternar rapidamente a saída de vídeo entre o monitor principal (tela interna) e a TV/projetor (tela externa) de forma automatizada.
- **Ícone na Bandeja (System Tray Icon):** Ícone dinâmico em formato de ventoinha (fan) gerado em tempo real com Pillow que muda de cor dependendo do status do RGB (colorido para ligado, cinza para desligado).
- **Interface Web Responsiva:** Painel de controle web para acessar e comandar as funções de qualquer dispositivo na mesma rede.

## 🛠️ Tecnologias Utilizadas

- **Backend:** Python, Flask, Pywinauto, Pystray, Pillow (PIL).
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla).
- **Automação de Sistema:** Windows Scripting / `DisplaySwitch.exe`.

## 📦 Requisitos e Instalação

### Requisitos:
- Sistema Operacional: Windows (necessário para `pywinauto` e `DisplaySwitch.exe`).
- ASUS Armoury Crate instalado (se for usar o controle de RGB).
- Python 3.x instalado.

### Passo a passo para rodar:

1. **Instale as dependências necessárias:**
   ```bash
   pip install flask pillow pystray pywinauto
   ```

2. **Inicie o servidor:**
   Execute o script principal:
   ```bash
   python app.py
   ```

3. **Acesse o painel web:**
   Abra o seu navegador e acesse:
   ```
   http://localhost:5000
   ```

## 📂 Estrutura do Projeto

- `app.py`: Código principal contendo o servidor Flask, a lógica de automação e o ícone de bandeja.
- `templates/index.html`: Página principal da interface web.
- `static/`: Contém os arquivos de estilo (`style.css`) e scripts front-end (`script.js`).
- `instalar_inicializacao.bat`: Utilitário para configurar a inicialização automática com o Windows e remover o delay padrão do sistema.
- `remover_inicializacao.bat`: Utilitário para remover a inicialização automática do Windows.
- `requirements.txt`: Lista de dependências.
