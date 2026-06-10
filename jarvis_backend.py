import os
import sys
import time
import ctypes
import subprocess
import webbrowser
import pyttsx3
import speech_recognition as sr
from google import genai
from google.genai import types
import threading
import pythoncom
from dotenv import load_dotenv

load_dotenv()

def volume_up():
    """Increase master volume on Windows by sending volume up key events."""
    # VK_VOLUME_UP = 0xAF
    ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)          # Press
    ctypes.windll.user32.keybd_event(0xAF, 0, 0x0002, 0)     # Release

def volume_down():
    """Decrease master volume on Windows by sending volume down key events."""
    # VK_VOLUME_DOWN = 0xAE
    ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)          # Press
    ctypes.windll.user32.keybd_event(0xAE, 0, 0x0002, 0)     # Release

def launch_vscode():
    """Robust launch for VS Code on Windows."""
    try:
        subprocess.Popen("code", shell=True)
        return True
    except Exception:
        pass
    
    # Common standard paths
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    vscode_path = os.path.join(local_app_data, "Programs", "Microsoft VS Code", "Code.exe")
    if os.path.exists(vscode_path):
        subprocess.Popen(vscode_path)
        return True
        
    prog_files = os.environ.get("ProgramFiles", "")
    vscode_path2 = os.path.join(prog_files, "Microsoft VS Code", "Code.exe")
    if os.path.exists(vscode_path2):
        subprocess.Popen(vscode_path2)
        return True

    prog_files_x86 = os.environ.get("ProgramFiles(x86)", "")
    vscode_path3 = os.path.join(prog_files_x86, "Microsoft VS Code", "Code.exe")
    if os.path.exists(vscode_path3):
        subprocess.Popen(vscode_path3)
        return True
        
    return False

def launch_chrome():
    """Robust launch for Google Chrome."""
    try:
        subprocess.Popen("start chrome", shell=True)
        return True
    except Exception:
        pass
        
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe")
    ]
    for path in chrome_paths:
        if os.path.exists(path):
            subprocess.Popen(path)
            return True
            
    # Fallback
    webbrowser.open("https://google.com")
    return True

def launch_notepad():
    """Launch Notepad."""
    try:
        subprocess.Popen("notepad.exe")
        return True
    except Exception:
        return False

def speak(text, engine, gui_queue):
    """Voice output wrapper that informs the GUI queue of speaking state, running in a separate thread."""
    def run_speech():
        try:
            gui_queue.put({"type": "status", "text": "SPEAKING"})
            gui_queue.put({"type": "response", "text": text})
            pythoncom.CoInitialize()
            thread_engine = pyttsx3.init()
            thread_engine.setProperty('rate', 170)
            voices = thread_engine.getProperty('voices')
            selected_voice = None
            for voice in voices:
                if "david" in voice.name.lower():
                    selected_voice = voice.id
                    break
            if selected_voice:
                thread_engine.setProperty('voice', selected_voice)
            thread_engine.say(text)
            thread_engine.runAndWait()
        except Exception as e:
            print(f"Speech thread error: {e}", file=sys.stderr)
        finally:
            gui_queue.put({"type": "status", "text": "LISTENING"})

    t = threading.Thread(target=run_speech, daemon=True)
    t.start()

def run_jarvis_backend(gui_queue, stop_event):
    """Main background loop for speech recognition and commands processing."""
    # Initialize pyttsx3 inside the thread to prevent COM marshalling issues.
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)  # Classic cool JARVIS pace
        voices = engine.getProperty('voices')
        # Try to select David or another male/neutral voice
        selected_voice = None
        for voice in voices:
            if "david" in voice.name.lower():
                selected_voice = voice.id
                break
        if selected_voice:
            engine.setProperty('voice', selected_voice)
    except Exception as e:
        print(f"Error initializing speech engine: {e}", file=sys.stderr)
        gui_queue.put({"type": "status", "text": "TTS ERROR"})
        return

    # Initialize Gemini API (new google-genai SDK)
    client = None
    config = None
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        client = genai.Client(api_key=api_key)
        config = types.GenerateContentConfig(
            system_instruction=(
                "You are JARVIS, a highly advanced artificial intelligence assistant. "
                "Address the user as 'Boss'. Your tone is professional, slightly formal, polite, and helpful. "
                "Keep all responses extremely concise, strictly under 3 sentences."
            )
        )
    except Exception as e:
        print(f"Error configuring Gemini Client: {e}", file=sys.stderr)

    # Initialize speech recognition
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    
    # Ambient noise calibration
    try:
        gui_queue.put({"type": "status", "text": "CALIBRATING"})
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1.0)
    except Exception as e:
        print(f"Error initializing microphone: {e}", file=sys.stderr)
        gui_queue.put({"type": "status", "text": "MIC ERROR"})
        speak("Could not access microphone, Boss.", engine, gui_queue)
        gui_queue.put({"type": "exit"})
        return

    # Startup greeting
    speak("Hello Boss, JARVIS is online.", engine, gui_queue)

    while not stop_event.is_set():
        try:
            gui_queue.put({"type": "status", "text": "LISTENING"})
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=1)
                audio = r.listen(source, timeout=5, phrase_time_limit=8)
                text = r.recognize_google(audio)
            
            gui_queue.put({"type": "status", "text": "PROCESSING"})
            command = text.lower().strip()
            gui_queue.put({"type": "command", "text": command})
            
            # Command matching routing
            if "open youtube" in command:
                speak("Opening YouTube, Boss.", engine, gui_queue)
                webbrowser.open("https://youtube.com")
            elif "open notepad" in command:
                speak("Opening Notepad, Boss.", engine, gui_queue)
                launch_notepad()
            elif "open chrome" in command:
                speak("Opening Chrome, Boss.", engine, gui_queue)
                launch_chrome()
            elif "open instagram" in command:
                speak("Opening Instagram, Boss.", engine, gui_queue)
                webbrowser.open("https://instagram.com")
            elif "open whatsapp" in command:
                speak("Opening WhatsApp, Boss.", engine, gui_queue)
                webbrowser.open("https://web.whatsapp.com")
            elif "open vs code" in command or "open vscode" in command:
                speak("Launching VS Code, Boss.", engine, gui_queue)
                launch_vscode()
            elif "open downloads" in command:
                speak("Opening Downloads folder, Boss.", engine, gui_queue)
                downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
                if os.path.exists(downloads_path):
                    os.startfile(downloads_path)
                else:
                    speak("Downloads directory not found, Boss.", engine, gui_queue)
            elif "open desktop" in command:
                speak("Opening Desktop folder, Boss.", engine, gui_queue)
                desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
                if os.path.exists(desktop_path):
                    os.startfile(desktop_path)
                else:
                    speak("Desktop directory not found, Boss.", engine, gui_queue)
            elif "shutdown" in command:
                speak("Shutting down the system, Boss. Goodbye.", engine, gui_queue)
                os.system("shutdown /s /t 5")
                gui_queue.put({"type": "exit"})
                break
            elif "restart" in command:
                speak("Restarting the system, Boss. See you soon.", engine, gui_queue)
                os.system("shutdown /r /t 5")
                gui_queue.put({"type": "exit"})
                break
            elif "volume up" in command:
                speak("Increasing volume, Boss.", engine, gui_queue)
                for _ in range(5):
                    volume_up()
            elif "volume down" in command:
                speak("Decreasing volume, Boss.", engine, gui_queue)
                for _ in range(5):
                    volume_down()
            elif "sleep" in command or "goodbye jarvis" in command:
                speak("Understood, Boss. Going to sleep now. Goodbye.", engine, gui_queue)
                gui_queue.put({"type": "exit"})
                break
            else:
                if command.strip():
                    if client:
                        gui_queue.put({"type": "status", "text": "PROCESSING"})
                        reply = None
                        models_to_try = [
                            "gemini-2.5-flash",
                            "gemini-2.0-flash",
                            "gemini-1.5-flash",
                            "gemini-1.5-pro",
                            "gemini-pro"
                        ]
                        for model in models_to_try:
                            try:
                                response = client.models.generate_content(
                                    model=model,
                                    contents=command,
                                    config=config
                                )
                                if response.text:
                                    reply = response.text.strip()
                                    break
                            except Exception as e:
                                print(f"Failed model {model}: {e}", file=sys.stderr)
                                continue
                        
                        if reply:
                            speak(reply, engine, gui_queue)
                        else:
                            speak("Sorry Boss, no models available right now.", engine, gui_queue)
                    else:
                        speak("My core intelligence engine is not configured, Boss.", engine, gui_queue)
            
        except sr.WaitTimeoutError:
            # Timed out waiting for phrase, retry loop to check stop_event
            continue
        except sr.UnknownValueError:
            # Did not catch any understandable word, keep listening
            continue
        except sr.RequestError:
            gui_queue.put({"type": "status", "text": "NETWORK ERROR"})
            time.sleep(2)
            continue
        except Exception as e:
            print(f"Loop error: {e}", file=sys.stderr)
            gui_queue.put({"type": "status", "text": "ERROR"})
            time.sleep(1)
            continue
            
    gui_queue.put({"type": "status", "text": "OFFLINE"})
