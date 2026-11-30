# FERRUM: Endless Sky - Launcher. Doppelklick startet ihn (ohne Konsolenfenster, wenn .pyw mit pythonw verknuepft ist).
# Die eigentliche Arbeit steht in tools/launcher/launcher.py; diese Datei startet nur und zeigt Startfehler an.
import os
import runpy
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
try:
    runpy.run_path(str(HERE / "tools" / "launcher" / "launcher.py"), run_name="__main__")
except SystemExit:
    raise
except BaseException:
    text = traceback.format_exc()
    try:
        with open(HERE / ".es-launcher.log", "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except OSError:
        pass
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0, "Der Launcher konnte nicht starten.\n\n" + text[-700:] + "\n\n(Steht auch in .es-launcher.log)",
                "FERRUM: Endless Sky - Launcher", 0x10)
        except Exception:
            pass
    else:
        sys.stderr.write(text)
    sys.exit(1)
