#!/usr/bin/env python3
import sys, os, math, time, subprocess
sys.path.insert(0, os.path.expanduser("~/dev_tools/voice_engine/libs"))

import tkinter as tk
try:
    import cv2, numpy as np
    HAS_CV = True
except Exception:
    HAS_CV = False

PUNCTE_REALE_GPS = [
    ("CAMERĂ ROVINIETĂ CNAIR — DN65 Piatra-Olt / Găneasa", 44.3852, 24.2611),
    ("RADAR FIX & CONTROL ISCTR — DN65 Slatina (Pod Olt)", 44.4268, 24.3415),
    ("CAMERĂ FIXĂ & CÂNTAR WIM — A1 KM 110 Pitești", 44.8565, 24.8692),
    ("CITITOR TAHOGRAF DSRC — A1 Sibiu / Boița", 45.6381, 24.2589),
    ("CONTROL VAMAL & CÂNTAR — Nădlac II (A1 Frontiera)", 46.1667, 20.7514)
]

def distanta_gps_metri(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin(math.radians(lat2-lat1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(lon2-lon1)/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
class RealDetectorApp:
    def __init__(self, r):
        self.r = r
        self.r.title("TRUCK BRANCOVENI GUARD V20.0 — DETECTOR OPTIC CAMERĂ & RADARE GPS REALE")
        self.r.geometry("980x620"); self.r.configure(bg="#03050a")
        self.cap = cv2.VideoCapture(0) if HAS_CV else None
        self.ultima_voce = 0

        top = tk.Frame(r, bg="#0a0f1d", highlightbackground="#fbbf24", highlightthickness=2); top.pack(fill="x", padx=12, pady=8)
        tk.Label(top, text="📷 DETECTOR OPTIC REAL (CAMERĂ BORD) & BAZĂ GPS RADARE / ISCTR", bg="#0a0f1d", fg="#fbbf24", font=("Sans", 11, "bold")).pack(side="left", padx=12, pady=8)

        body = tk.Frame(r, bg="#03050a"); body.pack(fill="both", expand=True, padx=12, pady=4)
        self.cv_cam = tk.Canvas(body, width=480, height=360, bg="#050811", highlightbackground="#10b981", highlightthickness=2)
        self.cv_cam.pack(side="left", padx=(0, 10))

        right = tk.Frame(body, bg="#0a0f1d", padx=12, pady=10); right.pack(side="right", fill="both", expand=True)
        self.lbl_opt = tk.Label(right, text="STATUS CAMERĂ: SE SCANEAZĂ INDICATOARE REALE...", bg="#111827", fg="#4ade80", font=("Monospace", 9, "bold"), pady=8)
        self.lbl_opt.pack(fill="x", pady=4)

        tk.Label(right, text="📡 PUNCTE GPS REALE ÎN PROXIMITATE (DN65 / A1 / RO):", bg="#0a0f1d", fg="#38bdf8", font=("Sans", 9, "bold")).pack(anchor="w", pady=(8, 4))
        for nume, plat, plon in PUNCTE_REALE_GPS:
            d_m = int(distanta_gps_metri(44.3667, 24.2833, plat, plon))
            f = tk.Frame(right, bg="#111827", highlightbackground="#334155", highlightthickness=1, padx=8, pady=5); f.pack(fill="x", pady=3)
            tk.Label(f, text=nume, bg="#111827", fg="#fbbf24", font=("Sans", 8, "bold")).pack(anchor="w")
            tk.Label(f, text=f"GPS: {plat:.4f}°N, {plon:.4f}°E  |  Distanță: {d_m/1000:.1f} km", bg="#111827", fg="white", font=("Monospace", 8)).pack(anchor="w")

        bf = tk.Frame(r, bg="#03050a"); bf.pack(fill="x", padx=12, pady=8)
        tk.Button(bf, text="🔊 TEST ALERTĂ VOCALĂ DETECȚIE REALĂ", bg="#15803d", fg="white", font=("Sans", 9, "bold"), padx=12, pady=7, command=lambda: self.alerta_voce("Atenție! Indicator rutier detectat de camera de bord!")).pack(side="left", padx=4)
        tk.Button(bf, text="✖ ÎNCHIDE DETECTOR", bg="#dc2626", fg="white", font=("Sans", 9, "bold"), padx=12, pady=7, command=self.inchide).pack(side="right", padx=4)
        self.scan_loop()

    def alerta_voce(self, msg):
        if time.time() - self.ultima_voce < 5: return
        self.ultima_voce = time.time()
        sp = os.path.expanduser("~/dev_tools/voice_engine/speak_portable.py")
        subprocess.Popen(["python3", sp, "ro", msg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def scan_loop(self):
        self.cv_cam.delete("all")
        ok = False
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                ok = True
                frame = cv2.resize(frame, (480, 360))
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                mask = cv2.inRange(hsv, np.array([0, 110, 80]), np.array([10, 255, 255])) | cv2.inRange(hsv, np.array([170, 110, 80]), np.array([180, 255, 255]))
                cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                detectat = False
                for c in cnts:
                    if cv2.contourArea(c) > 1200:
                        x, y, w, h = cv2.boundingRect(c)
                        if 0.75 <= (w / float(h)) <= 1.3:
                            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                            cv2.putText(frame, "SEMN RUTIER DETECTAT!", (x, max(20, y-8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
                            detectat = True
                if detectat:
                    self.lbl_opt.config(text="🚨 ALERTĂ: INDICATOR RUTIER DETECTAT DE CAMERĂ!", fg="#ef4444")
                    self.alerta_voce("Atenție! Indicator rutier detectat în fața camionului!")
                else:
                    self.lbl_opt.config(text="🟢 CAMERĂ ACTIVĂ: Se scanează drumul în timp real...", fg="#4ade80")
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                ppm = f"P6\n{rgb.shape[1]} {rgb.shape[0]}\n255\n".encode() + rgb.tobytes()
                self.img_tk = tk.PhotoImage(data=ppm)
                self.cv_cam.create_image(0, 0, anchor="nw", image=self.img_tk)
        if not ok:
            self.cv_cam.create_text(240, 160, text="📷 CAMERĂ VIDEO NECONECTATĂ SAU OCUPATĂ\n\nConectează o cameră web USB la laptop\npentru recunoașterea live a indicatoarelor!", fill="#fbbf24", font=("Sans", 10, "bold"), justify="center")
            self.lbl_opt.config(text="⚠️ Așteptare conexiune cameră USB (/dev/video0)...", fg="#fbbf24")
        self.r.after(90, self.scan_loop)

    def inchide(self):
        if self.cap: self.cap.release()
        self.r.destroy()

if __name__ == "__main__":
    root = tk.Tk(); RealDetectorApp(root); root.mainloop()
