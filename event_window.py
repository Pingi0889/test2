import tkinter as tk
from tkinter import ttk

class EventWindow:
    """
    Ein benutzerdefiniertes modales Popup-Fenster für "Geistesblitz"-Events.
    Es zeigt einen Text und eine variable Anzahl von Antwort-Buttons.
    """
    def __init__(self, root, title, text, options, callback):
        """
        Initialisiert das Event-Fenster.
        
        Args:
            root: Das übergeordnete Fenster (das Haupt-Tk-Objekt).
            title (str): Der Fenstertitel.
            text (str): Der Beschreibungstext (der "Geistesblitz").
            options (list): Eine Liste von Tupeln, z.B. [('Option 1', True), ('Option 2', False)]
            callback (function): Die Funktion, die aufgerufen wird, wenn eine Option gewählt wird.
                                 Sie erhält das Ergebnis (True/False) als Argument.
        """
        self.callback = callback
        
        self.window = tk.Toplevel(root)
        self.window.title(title)
        self.window.resizable(False, False)
        
        # Fenstermodalität: Blockiert die Interaktion mit dem Hauptfenster
        self.window.grab_set()
        self.window.focus_set()
        self.window.transient(root) # Bleibt über dem Hauptfenster
        
        main_frame = ttk.Frame(self.window, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Der Geistesblitz-Text
        text_label = ttk.Label(main_frame, text=text, wraplength=350, justify=tk.LEFT)
        text_label.pack(pady=(0, 20))
        
        # Frame für die Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, expand=True)
        
        # Erstellt die Buttons basierend auf den Optionen
        for (option_text, result) in options:
            btn = ttk.Button(
                button_frame,
                text=option_text,
                # lambda-Funktion, um das 'result' an den Handler zu binden
                command=lambda res=result: self._handle_choice(res)
            )
            btn.pack(fill=tk.X, pady=4)

    def _handle_choice(self, result):
        """
        Wird aufgerufen, wenn ein Button geklickt wird.
        Ruft den Callback auf und zerstört das Fenster.
        """
        self.callback(result)
        self.window.destroy()
