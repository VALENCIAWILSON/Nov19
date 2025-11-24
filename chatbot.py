import tkinter as tk
from tkinter import scrolledtext
import threading
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import speech_recognition as sr
import pyttsx3
import google.generativeai as genai
from time import sleep

# ====== CONFIGURACIÓN ======
AVATAR = "🤖"

# Tu API KEY de Gemini (reemplaza por tu clave real si corresponde)
genai.configure(api_key="AIzaSyCGEIsdSFry9xaetaN3Q7Gjb_FsoeV0Ycc")
modelo = genai.GenerativeModel("models/gemini-2.5-flash")

# ====== MOTOR DE VOZ ======
engine = pyttsx3.init()
engine.setProperty("rate", 170)
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[0].id)

# Variable compartida para el estado "hablando"
is_speaking = False

def hablar(texto):
    """Reproduce en voz la respuesta del chatbot.
    Esta función bloquea hasta que termina la reproducción, por eso la llamamos en un hilo.
    Mientras tanto la UI revisa la variable is_speaking para animar la boca."""
    global is_speaking
    def tarea():
        global is_speaking
        try:
            is_speaking = True
            engine.say(texto)
            engine.runAndWait()
        except Exception as e:
            print("Error en voz:", e)
        finally:
            is_speaking = False

    threading.Thread(target=tarea, daemon=True).start()


# ====== INTERFAZ ======
root = tk.Tk()
root.title("Asistente con Gemini + Avatar")
root.geometry("800x520")
root.configure(bg="#111")

# Contenedor principal horizontal: avatar | chat
main_frame = tk.Frame(root, bg="#111")
main_frame.pack(fill="both", expand=True, padx=10, pady=10)

# --- AVATAR (lado izquierdo) ---
avatar_frame = tk.Frame(main_frame, bg="#111")
avatar_frame.pack(side="left", fill="y", padx=(0,10))

CAN_W = 260
CAN_H = 260
canvas = tk.Canvas(avatar_frame, width=CAN_W, height=CAN_H, bg="#111", highlightthickness=0)
canvas.pack()

# Dibujar cabeza y rasgos base
head = canvas.create_oval(30, 20, CAN_W-30, CAN_H-30, fill="#f1c27d", outline="")  # cabeza
# ojos (circulos): usaremos IDs para manipularlos
eye_left = canvas.create_oval(85, 90, 115, 120, fill="white", outline="")
eye_right = canvas.create_oval(150, 90, 180, 120, fill="white", outline="")
pupil_left = canvas.create_oval(98, 102, 107, 111, fill="black", outline="")
pupil_right = canvas.create_oval(163, 102, 172, 111, fill="black", outline="")

# boca como oval o arco; la iremos escalando para "abrir/cerrar"
mouth = canvas.create_oval(110, 150, 150, 170, fill="#7b2e2e", outline="")

# mejillas (opcional)
cheek_l = canvas.create_oval(70, 130, 95, 150, fill="#ffb6b6", outline="")
cheek_r = canvas.create_oval(185, 130, 210, 150, fill="#ffb6b6", outline="")

# Texto debajo del avatar (opcional)
avatar_label = tk.Label(avatar_frame, text="Asistente", fg="white", bg="#111", font=("Arial", 12))
avatar_label.pack(pady=8)

# --- CHAT (lado derecho) ---
chat_frame = tk.Frame(main_frame, bg="#111")
chat_frame.pack(side="right", fill="both", expand=True)

chat_box = scrolledtext.ScrolledText(
    chat_frame, width=60, height=20, bg="#222", fg="white", font=("Arial", 12)
)
chat_box.pack(pady=10, padx=(0,10))
chat_box.insert(tk.END, f"{AVATAR}: Hola, soy tu asistente con Gemini. ¿Qué deseas hacer hoy?\n\n")

entry = tk.Entry(chat_frame, width=50, font=("Arial", 14))
entry.pack(pady=5, padx=(0,10))


# ====== ANIMACIONES DEL AVATAR ======
blink_interval_ms = 4000  # cada cuanto parpadea (aprox)
last_blink_time = 0

# Estado de parpadeo: 0 abierto, 1 cerrando/abierto (simple)
eye_open = True

def set_eyes(open_eyes: bool):
    """Cambia el tamaño/forma de los ojos para simular parpadeo."""
    if open_eyes:
        # ojos abiertos
        canvas.coords(eye_left, 85, 90, 115, 120)
        canvas.coords(eye_right, 150, 90, 180, 120)
        # pupilas visibles
        canvas.coords(pupil_left, 98, 102, 107, 111)
        canvas.coords(pupil_right, 163, 102, 172, 111)
    else:
        # ojos cerrados: líneas finas (simular párpado)
        canvas.coords(eye_left, 85, 105, 115, 105)
        canvas.coords(eye_right, 150, 105, 180, 105)
        canvas.coords(pupil_left, 0,0,0,0)   # ocultar pupilas
        canvas.coords(pupil_right, 0,0,0,0)

def animate_blink():
    """Loop que hace parpadear cada cierto tiempo."""
    # parpadeo simple: cerrar, esperar 120ms, abrir
    set_eyes(False)
    root.after(120, lambda: set_eyes(True))
    # schedule siguiente parpadeo con algo de aleatoriedad
    delay = blink_interval_ms + np.random.randint(-1200, 1200)
    root.after(max(1200, delay), animate_blink)

# comenzar parpadeo recurrente (con un primer retraso aleatorio para natural)
root.after(800 + np.random.randint(0, 1500), animate_blink)


# Boca: animación de apertura cuando is_speaking == True
mouth_open_amount = 0  # 0 = cerrado, >0 abierto
mouth_min = (110, 150, 150, 170)  # coords cerrada
mouth_max = (100, 145, 160, 195)  # coords abierta

def interpolate_coords(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))

def mouth_anim_loop():
    """Ciclo que actualiza la boca según si el motor de voz está hablando."""
    global mouth_open_amount
    if is_speaking:
        # oscila entre 0.2 y 1.0 para simular hablar
        mouth_open_amount = 0.2 + 0.8 * abs(np.sin( (time_ms() / 80.0) ))
        coords = interpolate_coords(mouth_min, mouth_max, mouth_open_amount)
        canvas.coords(mouth, *coords)
    else:
        # cerrar boca suavemente
        coords = interpolate_coords(mouth_min, mouth_max, mouth_open_amount)
        # disminuir apertura
        mouth_open_amount = max(0.0, mouth_open_amount - 0.20)
        coords = interpolate_coords(mouth_min, mouth_max, mouth_open_amount)
        canvas.coords(mouth, *coords)
    root.after(60, mouth_anim_loop)

def time_ms():
    """Tiempo en ms (rápido)"""
    import time
    return int(time.time() * 1000)

# iniciar loop de boca
root.after(60, mouth_anim_loop)


# ====== LÓGICA DEL BOT ======
def procesar_mensaje(texto_usuario):
    chat_box.insert(tk.END, f"👤 Tú: {texto_usuario}\n")
    chat_box.see(tk.END)

    try:
        respuesta = modelo.generate_content(texto_usuario)
        respuesta_texto = respuesta.text

        chat_box.insert(tk.END, f"{AVATAR}: {respuesta_texto}\n\n")
        chat_box.see(tk.END)

        # ——— RESPUESTA POR VOZ (esto lanza hilo interno que activa is_speaking) ———
        hablar(respuesta_texto)

    except Exception as e:
        chat_box.insert(tk.END, f"⚠ Error en Gemini: {e}\n")
        chat_box.see(tk.END)

# ====== THREAD PARA EVITAR BLOQUEOS ======
def procesar_mensaje_thread():
    texto = entry.get().strip()
    if texto == "":
        return
    entry.delete(0, tk.END)
    threading.Thread(target=procesar_mensaje, args=(texto,), daemon=True).start()

# ====== AUDIO (grabación y reconocimiento) ======
def grabar_audio(duracion=4, fs=44100):
    audio = sd.rec(int(duracion * fs), samplerate=fs, channels=1, dtype=np.int16)
    sd.wait()
    archivo = "voz_temp.wav"
    write(archivo, fs, audio)
    return archivo

def escuchar_voz():
    chat_box.insert(tk.END, "🎤 Escuchando...\n")
    chat_box.see(tk.END)

    def tarea_voz():
        archivo = grabar_audio()
        recognizer = sr.Recognizer()

        try:
            with sr.AudioFile(archivo) as source:
                audio = recognizer.record(source)
            texto = recognizer.recognize_google(audio, language="es-ES")

            procesar_mensaje(texto)

        except Exception:
            chat_box.insert(tk.END, "⚠ No entendí, intenta de nuevo.\n")
            chat_box.see(tk.END)

    threading.Thread(target=tarea_voz, daemon=True).start()

# ====== BOTONES ======
frame = tk.Frame(chat_frame, bg="#111")
frame.pack(pady=10)

btn_hablar = tk.Button(frame, text="🎙 Hablar (voz)", font=("Arial", 14), command=escuchar_voz)
btn_hablar.grid(row=0, column=0, padx=10)

btn_enviar = tk.Button(frame, text="💬 Enviar texto", font=("Arial", 14), command=procesar_mensaje_thread)
btn_enviar.grid(row=0, column=1, padx=10)

root.bind("<Return>", lambda event: procesar_mensaje_thread())

# Iniciar loop de animación de boca/parpadeo ya programado
root.mainloop()
