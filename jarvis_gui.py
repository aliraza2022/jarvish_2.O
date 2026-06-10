import tkinter as tk
from tkinter import font as tkfont
import threading
import queue
import math
import sys
from jarvis_backend import run_jarvis_backend

class JarvisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S.")
        self.root.geometry("500x680")
        self.root.resizable(False, False)
        
        # Color Palette
        self.bg_dark = "#0A0E17"       # Deep tech blue/black
        self.bg_card = "#121A2E"       # Card container blue
        self.accent_cyan = "#00E5FF"    # Neon cyan
        self.accent_blue = "#0088FF"    # Tech blue
        self.accent_orange = "#FF9100"  # Calibration warning orange
        self.text_white = "#F0F5FF"     # Off-white
        self.text_dim = "#7C8BA1"       # Dim cool gray
        self.inactive_gray = "#2E3B52"  # Offline gray
        
        self.root.configure(bg=self.bg_dark)
        
        # Window closing handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Queue for cross-thread communications
        self.gui_queue = queue.Queue()
        self.stop_event = threading.Event()
        
        # Animation state
        self.pulse_val = 0.0
        self.status = "INITIALIZING"
        self.last_command = "None"
        self.last_response = "Waiting for activation..."
        self.rotation_angle = 0
        
        # Setup UI layout
        self.create_widgets()
        
        # Start backend thread
        self.backend_thread = threading.Thread(
            target=run_jarvis_backend,
            args=(self.gui_queue, self.stop_event),
            daemon=True
        )
        self.backend_thread.start()
        
        # Start queue processing and animation
        self.process_queue()
        self.animate()

    def create_widgets(self):
        # Font styling
        self.title_font = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        self.subtitle_font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.status_font = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.label_font = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.text_font = tkfont.Font(family="Consolas", size=11)
        
        # Header Title
        title_label = tk.Label(
            self.root, 
            text="J.A.R.V.I.S.", 
            font=self.title_font, 
            fg=self.accent_cyan, 
            bg=self.bg_dark
        )
        title_label.pack(pady=(20, 5))
        
        sub_label = tk.Label(
            self.root, 
            text="INTELLIGENT WINDOWS ASSISTANT", 
            font=self.subtitle_font, 
            fg=self.text_dim, 
            bg=self.bg_dark
        )
        sub_label.pack(pady=(0, 20))
        
        # Arc Reactor/Visualizer Canvas
        self.canvas = tk.Canvas(
            self.root, 
            width=240, 
            height=240, 
            bg=self.bg_dark, 
            highlightthickness=0
        )
        self.canvas.pack(pady=10)
        
        # Status Label
        self.status_label = tk.Label(
            self.root, 
            text="STATUS: INITIALIZING", 
            font=self.status_font, 
            fg=self.accent_blue, 
            bg=self.bg_dark
        )
        self.status_label.pack(pady=10)
        
        # Info Panel Card
        card_frame = tk.Frame(self.root, bg=self.bg_card, bd=0)
        card_frame.pack(fill="both", expand=True, padx=25, pady=(10, 25))
        
        # Command Section
        cmd_title = tk.Label(
            card_frame, 
            text="LAST RECOGNIZED COMMAND:", 
            font=self.label_font, 
            fg=self.accent_cyan, 
            bg=self.bg_card
        )
        cmd_title.pack(anchor="w", padx=20, pady=(15, 2))
        
        self.cmd_val = tk.Label(
            card_frame, 
            text="None", 
            font=self.text_font, 
            fg=self.text_white, 
            bg=self.bg_card,
            wraplength=400,
            justify="left"
        )
        self.cmd_val.pack(anchor="w", padx=20, pady=(0, 15))
        
        # Separator line
        sep = tk.Frame(card_frame, height=1, bg=self.inactive_gray)
        sep.pack(fill="x", padx=20, pady=2)
        
        # Response Section
        resp_title = tk.Label(
            card_frame, 
            text="JARVIS VOICE RESPONSE:", 
            font=self.label_font, 
            fg=self.accent_blue, 
            bg=self.bg_card
        )
        resp_title.pack(anchor="w", padx=20, pady=(15, 2))
        
        # Response Scrollable Frame
        resp_container = tk.Frame(card_frame, bg=self.bg_card)
        resp_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.resp_val = tk.Text(
            resp_container,
            font=self.text_font,
            fg=self.text_white,
            bg=self.bg_card,
            bd=0,
            highlightthickness=0,
            wrap="word",
            height=6
        )
        scrollbar = tk.Scrollbar(resp_container, command=self.resp_val.yview, bg=self.bg_card, elementborderwidth=0)
        self.resp_val.config(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.resp_val.pack(side="left", fill="both", expand=True)

        self.resp_val.insert("1.0", "Initializing system modules, Boss...")
        self.resp_val.config(state="disabled")

    def update_status_style(self, status):
        """Updates colors and labels dynamically based on state."""
        self.status = status
        self.status_label.config(text=f"STATUS: {status}")
        
        if status in ("LISTENING", "INITIALIZING"):
            self.status_label.config(fg=self.accent_cyan)
        elif status == "PROCESSING":
            self.status_label.config(fg=self.accent_blue)
        elif status == "SPEAKING":
            self.status_label.config(fg=self.accent_cyan)
        elif status == "CALIBRATING":
            self.status_label.config(fg=self.accent_orange)
        else:
            self.status_label.config(fg=self.text_dim)

    def draw_reactor(self, center_x, center_y, pulse):
        self.canvas.delete("all")
        
        # Assign colors based on current status
        if self.status == "LISTENING":
            color_core = self.accent_cyan
            color_ring = self.accent_blue
            pulse_mult = 1.0
        elif self.status == "SPEAKING":
            color_core = self.accent_cyan
            color_ring = self.accent_cyan
            pulse_mult = 2.0
        elif self.status == "PROCESSING":
            color_core = self.accent_blue
            color_ring = self.accent_cyan
            pulse_mult = 1.5
        elif self.status == "CALIBRATING":
            color_core = self.accent_orange
            color_ring = self.accent_orange
            pulse_mult = 0.8
        else: # OFFLINE / SLEEP
            color_core = self.inactive_gray
            color_ring = self.inactive_gray
            pulse_mult = 0.0
            
        # Draw background elements
        self.canvas.create_oval(
            center_x - 100, center_y - 100,
            center_x + 100, center_y + 100,
            outline=self.inactive_gray, width=1, dash=(4, 4)
        )
        
        # Pulsing circle calculation
        sin_pulse = math.sin(pulse)
        core_radius = 35 + 8 * sin_pulse * pulse_mult
        outer_radius = 80 + 12 * sin_pulse * pulse_mult
        
        # Outer thick tech ring (dashed/segmented)
        # If processing, rotate the dash segments
        start_ang = self.rotation_angle if self.status == "PROCESSING" else 0
        for i in range(8):
            angle_start = start_ang + i * 45 + 5
            angle_extent = 35
            self.canvas.create_arc(
                center_x - outer_radius, center_y - outer_radius,
                center_x + outer_radius, center_y + outer_radius,
                start=angle_start, extent=angle_extent,
                style="arc", outline=color_ring, width=4
            )
            
        # Glowing middle circle
        self.canvas.create_oval(
            center_x - 55, center_y - 55,
            center_x + 55, center_y + 55,
            outline=color_ring, width=1
        )
        
        # Glowing core
        # Radial segments inside core
        for i in range(12):
            angle = math.radians(i * 30 + (self.rotation_angle * 0.5 if self.status == "PROCESSING" else 0))
            x1 = center_x + (core_radius - 12) * math.cos(angle)
            y1 = center_y + (core_radius - 12) * math.sin(angle)
            x2 = center_x + core_radius * math.cos(angle)
            y2 = center_y + core_radius * math.sin(angle)
            self.canvas.create_line(x1, y1, x2, y2, fill=color_core, width=3)
            
        # Solid center circle
        self.canvas.create_oval(
            center_x - 15, center_y - 15,
            center_x + 15, center_y + 15,
            fill=color_core, outline=self.text_white, width=1
        )

    def animate(self):
        self.pulse_val += 0.15
        if self.status == "PROCESSING":
            self.rotation_angle = (self.rotation_angle + 6) % 360
        elif self.status == "LISTENING":
            self.rotation_angle = (self.rotation_angle + 1) % 360
            
        self.draw_reactor(120, 120, self.pulse_val)
        
        # Run at ~30 FPS
        self.root.after(33, self.animate)

    def process_queue(self):
        """Processes incoming status, commands, and responses from backend."""
        try:
            while True:
                msg = self.gui_queue.get_nowait()
                msg_type = msg.get("type")
                
                if msg_type == "status":
                    self.update_status_style(msg.get("text"))
                elif msg_type == "command":
                    text = msg.get("text", "")
                    if text:
                        self.cmd_val.config(text=text.upper())
                elif msg_type == "response":
                    text = msg.get("text", "")
                    self.resp_val.config(state="normal")
                    self.resp_val.delete("1.0", "end")
                    self.resp_val.insert("1.0", text)
                    self.resp_val.config(state="disabled")
                    self.resp_val.see("end")
                elif msg_type == "exit":
                    # Exit gracefully after a small delay
                    self.root.after(1000, self.clean_exit)
                    
                self.gui_queue.task_done()
        except queue.Empty:
            pass
            
        # Poll the queue every 100ms
        self.root.after(100, self.process_queue)

    def on_closing(self):
        """Standard window close button event handler."""
        self.clean_exit()

    def clean_exit(self):
        """Sets the stop event and closes the Tkinter window."""
        self.stop_event.set()
        self.root.destroy()
        sys.exit(0)

if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisApp(root)
    root.mainloop()
