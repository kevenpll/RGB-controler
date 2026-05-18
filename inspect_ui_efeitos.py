from pywinauto import Application
import sys
import time

def inspect():
    try:
        app = Application(backend="uia").connect(title_re=".*Armoury Crate.*")
        dlg = app.top_window()
        time.sleep(1)
        with open("ui_tree_efeitos.txt", "w", encoding="utf-8") as f:
            sys.stdout = f
            dlg.print_control_identifiers(depth=7)
            sys.stdout = sys.__stdout__
        print("Árvore UI salva em ui_tree_efeitos.txt")
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    inspect()
