#!/usr/bin/env python3
import tkinter as tk
from tkinter import messagebox, simpledialog
import os, subprocess, math, time, random, glob, shutil

DEPOZIT_DIR = os.path.expanduser("~/Desktop/DEPOZIT_MASTER_TRUCK_BRANCOVENI")

LIMBI_20 = [
    ("RO", "ro", "Română", "Atenție la 200 metri:"), ("EN", "en", "English", "Attention at 200 meters:"),
    ("DE", "de", "Deutsch", "Achtung in 200 Metern:"), ("FR", "fr", "Français", "Attention à 200 mètres:"),
    ("IT", "it", "Italiano", "Attenzione a 200 metri:"), ("ES", "es", "Español", "Atención a 200 metros:"),
    ("HU", "hu", "Magyar", "Figyelem 200 méterre:"), ("BG", "bg", "Български", "Внимание след 200 метра:"),
    ("TR", "tr", "Türkçe", "Dikkat 200 metre ileride:"), ("PL", "pl", "Polski", "Uwaga za 200 metrów:"),
    ("NL", "nl", "Nederlands", "Let op over 200 meter:"), ("CS", "cs", "Čeština", "Pozor za 200 metrů:"),
    ("SK", "sk", "Slovenčina", "Pozor za 200 metrov:"), ("SR", "sr", "Srpski", "Pažnja za 200 metara:"),
    ("EL", "el", "Ελληνικά", "Προσοχή στα 200 μέτρα:"), ("UK", "uk", "Українська", "Увага через 200 метрів:"),
    ("RU", "ru", "Русский", "Внимание через 200 метров:"), ("SV", "sv", "Svenska", "Varning om 200 meter:"),
    ("DA", "da", "Dansk", "Bemærk om 200 meter:"), ("PT", "pt", "Português", "Atenção a 200 metros:")
]

SEMNE_200M = [
    ("70", "LIMITĂ VITEZĂ 70 KM/H", {"RO": "Limită de viteză 70 kilometri pe oră", "EN": "Speed limit 70 kilometers per hour", "DE": "Tempolimit 70 Stundenkilometer"}, "#ef4444", "cerc"),
    ("3.9m", "POD ÎNĂLȚIME MAX 3.9m", {"RO": "Atenție pod înălțime maximă 3 virgulă 9 metri", "EN": "Low bridge maximum height 3.9 meters", "DE": "Niedrige Brücke 3 Komma 9 Meter"}, "#ef4444", "cerc"),
    ("7.5t", "RESTRICȚIE TONAJ 7.5 TONE", {"RO": "Restricție de tonaj 7 virgulă 5 tone", "EN": "Weight restriction 7.5 tons", "DE": "Gewichtsbeschränkung 7 Komma 5 Tonnen"}, "#ef4444", "cerc"),
    ("!", "CURBĂ PERICULOASĂ", {"RO": "Curbă deosebit de periculoasă, reduceți viteza", "EN": "Dangerous curve ahead, reduce speed", "DE": "Gefährliche Kurve voraus"}, "#fbbf24", "triunghi"),
    ("RADAR", "RADAR & CÂNTAR ISCTR", {"RO": "Radar fix și cântar control ISCTR înainte", "EN": "Fixed speed camera and weigh station ahead", "DE": "Radarkontrolle und Wiegestation voraus"}, "#38bdf8", "patrat")
]

ETAPE_20 = [
    ("01", "01. RAM 4GB"), ("02", "02. Licente"), ("03", "03. Certif. 20"), ("04", "04. Windows"), ("05", "05. Linux"),
    ("06", "06. macOS"), ("07", "07. Mobile App"), ("08", "08. ISO Boot"), ("09", "09. Cockpit OBD"), ("10", "10. Tahograf"),
    ("11", "11. Manager CMR"), ("12", "12. 1.000 AI"), ("13", "13. Semne AV"), ("14", "14. Contract B2B"), ("15", "15. Lidar ADAS"),
    ("16", "16. Politie/ISCTR"), ("17", "17. Manual 20"), ("18", "18. Messenger"), ("19", "19. Radare"), ("20", "20. Satelit GNSS")
]
class PanoramicCockpitV20:
    def __init__(self, root):
        self.root = root
        self.root.title("TRUCK BRANCOVENI GUARD V20.0 — PANORAMIC COCKPIT (CEO JULYANO DON)")
        self.root.geometry("1240x760"); self.root.configure(bg="#02040a")
        self.viteza, self.gear_ang, self.road_offset, self.km_parcursi = 86.0, 0.0, 0.0, 1420.5
        self.mod_nava = "HYPER-DRIVE AI"
        self.scut_pct = 100
        self.raza_scan = 500
        self.semn_idx, self.dist_semn, self.limba_idx = 0, 200, 0
        self.nr_camion = "OT-20-TZA • CEO JULYANO DON"
        self.tema_col, self.tema_bg = "#10b981", "#02060f"
        self.lang_btns = []
        self.tts_bin = shutil.which("espeak-ng") or shutil.which("espeak") or shutil.which("spd-say")

        top = tk.Frame(root, bg="#060c18", highlightbackground="#fbbf24", highlightthickness=2); top.pack(fill="x", padx=10, pady=(6, 2))
        tk.Label(top, text="✈️ TRUCK BRÂNCOVENI GUARD V20.0 — PANORAMIC COCKPIT", bg="#060c18", fg="#fbbf24", font=("Sans", 12, "bold")).pack(side="left", padx=10, pady=5)
        for t_n, t_c, t_b in [("🌌 Cyber", "#10b981", "#02060f"), ("👑 24K Gold", "#fbbf24", "#090702"), ("☀️ Zi", "#38bdf8", "#0b1528"), ("🚨 Night", "#ef4444", "#0d0202")]:
            tk.Button(top, text=t_n, bg="#111827", fg=t_c, font=("Sans", 8, "bold"), padx=6, command=lambda c=t_c, b=t_b: self.aplica_tema(c, b)).pack(side="left", padx=2)
        tk.Button(top, text="🚛 NR. CAMION", bg="#b45309", fg="white", font=("Sans", 8, "bold"), padx=6, command=self.schimba_camion).pack(side="left", padx=4)
        for m_txt, m_col, m_rz in [("🌿 ECO", "#15803d", 200), ("⚡ TURBO", "#0284c7", 350), ("🚀 HYPER-DRIVE", "#9333ea", 500)]:
            tk.Button(top, text=m_txt, bg=m_col, fg="white", font=("Sans", 8, "bold"), padx=6,
                      command=lambda mt=m_txt, mr=m_rz: self.set_propulsie(mt, mr)).pack(side="left", padx=2)
        self.lbl_clock = tk.Label(top, text="", bg="#060c18", fg="#38bdf8", font=("Monospace", 9, "bold")); self.lbl_clock.pack(side="right", padx=10)

        lang_f = tk.Frame(root, bg="#0a0f1d", highlightbackground="#38bdf8", highlightthickness=1); lang_f.pack(fill="x", padx=10, pady=2)
        tk.Label(lang_f, text="🗣️ VOCE:", bg="#0a0f1d", fg="#fbbf24", font=("Sans", 8, "bold")).pack(side="left", padx=6)
        for i_l, (c_l, _, _, _) in enumerate(LIMBI_20):
            b = tk.Button(lang_f, text=c_l, bg="#fbbf24" if i_l==0 else "#0f172a", fg="#02040a" if i_l==0 else "#38bdf8", font=("Sans", 8, "bold"), padx=5, pady=1, command=lambda idx=i_l: self.set_limba(idx))
            b.pack(side="left", padx=1, pady=2); self.lang_btns.append(b)
        tk.Button(lang_f, text="🔇 STOP", bg="#dc2626", fg="white", font=("Sans", 8, "bold"), padx=6, pady=1, command=lambda: subprocess.run(["pkill", "-f", "speak_portable.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)).pack(side="right", padx=6)

        mid = tk.Frame(root, bg="#02040a"); mid.pack(fill="both", expand=True, padx=10, pady=4)
        self.cv_hud = tk.Canvas(mid, bg="#02060f", highlightbackground="#10b981", highlightthickness=2); self.cv_hud.pack(side="left", fill="both", expand=True, padx=(0, 5))
        self.cv_inst = tk.Canvas(mid, bg="#040814", highlightbackground="#fbbf24", highlightthickness=2); self.cv_inst.pack(side="right", fill="both", expand=True, padx=(5, 0))

        bot_grid = tk.Frame(root, bg="#060c18", highlightbackground="#1e293b", highlightthickness=1); bot_grid.pack(fill="x", padx=10, pady=(2, 6))
        for idx, (px, tit) in enumerate(ETAPE_20):
            r, c = divmod(idx, 10)
            tk.Button(bot_grid, text=tit, bg="#0f172a", fg="#fbbf24" if idx in (8,11,14,15,18,19) else "#38bdf8", font=("Sans", 8, "bold"), pady=6, command=lambda p=px: self.lanseaza(p)).grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
        for c in range(10): bot_grid.columnconfigure(c, weight=1)
        self.vorbeste_acum(); self.anima()
    def set_propulsie(self, mod, raza):
        self.mod_nava = mod
        self.raza_scan = raza
        self.dist_semn = float(raza)

    def aplica_tema(self, col, bg):
        self.tema_col, self.tema_bg = col, bg; self.cv_hud.config(bg=bg)

    def schimba_camion(self):
        nou = simpledialog.askstring("Personalizare", "Nr. Camion / Sofer:", initialvalue=self.nr_camion)
        if nou: self.nr_camion = nou

    def set_limba(self, idx):
        self.limba_idx = idx
        for i, b in enumerate(self.lang_btns): b.config(bg="#fbbf24" if i==idx else "#0f172a", fg="#02040a" if i==idx else "#38bdf8")
        self.vorbeste_acum()

    def vorbeste_acum(self):
        subprocess.run(["pkill", "-f", "speak_portable.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cod_l, voice_id, _, prefix = LIMBI_20[self.limba_idx]
        _, titlu_s, trad_dict, _, _ = SEMNE_200M[self.semn_idx]
        fraza = f"{prefix} {trad_dict.get(cod_l, trad_dict.get('EN', titlu_s))}"
        sp = os.path.expanduser("~/dev_tools/voice_engine/speak_portable.py")
        subprocess.Popen(["python3", sp, voice_id, fraza], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def lanseaza(self, prefix):
        foldere = sorted(glob.glob(os.path.join(DEPOZIT_DIR, f"{prefix}_*")))
        if not foldere: return
        py_f = sorted(glob.glob(os.path.join(foldere[0], "*.py")))
        ht_f = sorted(glob.glob(os.path.join(foldere[0], "*.html")))
        if py_f: subprocess.Popen(["python3", py_f[0]])
        elif ht_f: subprocess.Popen(["xdg-open", ht_f[0]])
        else: subprocess.Popen(["xdg-open", foldere[0]])

    def draw_gear(self, cv, cx, cy, r_out, r_in, teeth, ang, col):
        pts = []
        for i in range(teeth * 2):
            rad = r_out if i % 2 == 0 else r_in
            a = math.radians(ang + i * (360.0 / (teeth * 2)))
            pts.extend([cx + math.cos(a) * rad, cy + math.sin(a) * rad])
        cv.create_polygon(pts, fill=col, outline="white", width=1)
        cv.create_oval(cx - r_in*0.45, cy - r_in*0.45, cx + r_in*0.45, cy + r_in*0.45, fill="#040814", outline="#fbbf24", width=2)
    def anima(self):
        self.lbl_clock.config(text=time.strftime("%Y-%m-%d | %H:%M:%S"))
        mult = 2.2 if "HYPER" in self.mod_nava else (1.4 if "TURBO" in self.mod_nava else 1.0)
        self.viteza = max(80, min(90, self.viteza + random.uniform(-0.3, 0.4)))
        self.gear_ang = (self.gear_ang + 5 * mult) % 360
        self.road_offset = (self.road_offset + (self.viteza * 0.14 * mult)) % 40
        self.km_parcursi += (self.viteza / 3600.0) * 0.08 * mult
        self.dist_semn -= 2.5 * mult
        if self.dist_semn <= 0:
            self.dist_semn = float(self.raza_scan); self.semn_idx = (self.semn_idx + 1) % len(SEMNE_200M); self.vorbeste_acum()

        cod, titlu_s, trad_dict, col_s, forma = SEMNE_200M[self.semn_idx]
        cod_l, _, nume_l, _ = LIMBI_20[self.limba_idx]
        sub_s = trad_dict.get(cod_l, trad_dict.get("EN", titlu_s))

        w1, h1 = self.cv_hud.winfo_width() or 580, self.cv_hud.winfo_height() or 480
        cx1, cy1 = w1 // 2, h1 // 2
        self.cv_hud.delete("all")
        self.cv_hud.create_rectangle(20, 12, w1-20, 36, outline=self.tema_col, fill="#041218")
        self.cv_hud.create_text(cx1, 24, text=f"◄ 285° NV | {self.nr_camion} | LIMBĂ: {nume_l.upper()} ►", fill=self.tema_col, font=("Monospace", 9, "bold"))
        self.cv_hud.create_polygon(cx1-230, h1-12, cx1-38, cy1+8, cx1+38, cy1+8, cx1+230, h1-12, fill="#09111e", outline="#38bdf8", width=2)
        # Marcaje centrale sosea in miscare rapida
        for step_y in range(0, int(h1 - cy1 - 25), 40):
            y_pos = cy1 + 12 + ((step_y + self.road_offset) % (h1 - cy1 - 25))
            prog = (y_pos - (cy1 + 12)) / max(1, (h1 - cy1 - 25))
            seg_len = 6 + int(prog * 18)
            w_line = 2 + int(prog * 3)
            self.cv_hud.create_line(cx1, y_pos, cx1, min(h1-14, y_pos + seg_len), fill="#fbbf24", width=w_line)
        # Stalp semn rutier pe marginea dreapta a drumului care se apropie de la 200m
        p_sign = max(0.0, min(1.0, (float(self.raza_scan) - self.dist_semn) / float(self.raza_scan)))
        sx = cx1 + 45 + int(p_sign * 165)
        sy = cy1 + 15 + int(p_sign * (h1 - cy1 - 55))
        sr = 6 + int(p_sign * 18)
        self.cv_hud.create_line(sx, sy, sx, sy + sr*2, fill="#94a3b8", width=2)
        self.cv_hud.create_oval(sx-sr, sy-sr, sx+sr, sy+sr, fill="white", outline=col_s, width=3)
        self.cv_hud.create_text(cx1, h1-26, text=f"🛣️ DISTANȚĂ PARCURSĂ: {self.km_parcursi:.2f} KM  |  VITEZĂ REALĂ: {self.viteza:.1f} KM/H", fill="#4ade80", font=("Monospace", 8, "bold"))

        self.cv_hud.create_rectangle(cx1-145, 50, cx1+145, 195, fill="#0a0f1d", outline=col_s, width=3)
        self.cv_hud.create_text(cx1, 65, text=f"📡 DETECTAT LA {int(self.dist_semn)} METRI [{cod_l}]", fill="#fbbf24", font=("Monospace", 9, "bold"))
        if forma == "cerc":
            self.cv_hud.create_oval(cx1-32, 78, cx1+32, 142, fill="white", outline="#ef4444", width=6)
            self.cv_hud.create_text(cx1, 110, text=cod, fill="black", font=("Sans", 13, "bold"))
        elif forma == "triunghi":
            self.cv_hud.create_polygon(cx1, 76, cx1-34, 142, cx1+34, 142, fill="white", outline="#ef4444", width=5)
            self.cv_hud.create_text(cx1, 120, text=cod, fill="black", font=("Sans", 12, "bold"))
        else:
            self.cv_hud.create_rectangle(cx1-32, 80, cx1+32, 140, fill="#0284c7", outline="white", width=3)
            self.cv_hud.create_text(cx1, 110, text=cod, fill="white", font=("Sans", 10, "bold"))
        self.cv_hud.create_text(cx1, 160, text=titlu_s, fill="white", font=("Sans", 9, "bold"))
        self.cv_hud.create_text(cx1, 180, text=sub_s, fill=col_s, font=("Sans", 8, "bold"), width=270)

        w2, h2 = self.cv_inst.winfo_width() or 580, self.cv_inst.winfo_height() or 480
        self.cv_inst.delete("all")
        self.cv_inst.create_text(w2//2, 22, text="INSTRUMENTE BORD AVIONIC & ANGRENAJ 1.000 ROBOȚI AI", fill="#fbbf24", font=("Sans", 10, "bold"))
        self.cv_inst.create_arc(35, 45, 235, 235, start=0, extent=180, outline="#1e293b", width=15, style="arc")
        ext = int((self.viteza / 120.0) * 180)
        self.cv_inst.create_arc(35, 45, 235, 235, start=180-ext, extent=ext, outline="#10b981", width=15, style="arc")
        self.cv_inst.create_text(135, 130, text=f"{self.viteza:.0f} KM/H", fill="white", font=("Sans", 18, "bold"))
        self.cv_inst.create_text(135, 160, text=f"MOD: {self.mod_nava}", fill="#c084fc", font=("Monospace", 8, "bold"))
        self.cv_inst.create_rectangle(30, 185, w2-30, 222, fill="#09111e", outline="#a855f7", width=2)
        self.cv_inst.create_text(w2//2, 203, text=f"🛸 SCUT DEFLECTOR 360°: {self.scut_pct}%  |  RAZA LIDAR: {self.raza_scan}M  |  REACTOR AI: 100%", fill="#e879f9", font=("Monospace", 8, "bold"))

        rpm = int(1100 + (self.viteza - 60) * 18)
        self.cv_inst.create_arc(w2-235, 45, w2-35, 235, start=0, extent=180, outline="#1e293b", width=15, style="arc")
        self.cv_inst.create_arc(w2-235, 45, w2-35, 235, start=60, extent=120, outline="#38bdf8", width=15, style="arc")
        self.cv_inst.create_text(w2-135, 130, text=f"{rpm} RPM", fill="white", font=("Sans", 17, "bold"))
        self.cv_inst.create_text(w2-135, 160, text="TURBO 1.9 BAR • ADBLUE 94%", fill="#fbbf24", font=("Monospace", 8, "bold"))

        gx, gy = w2 // 2, h2 - 125
        self.draw_gear(self.cv_inst, gx-65, gy, 52, 40, 12, self.gear_ang, "#d97706")
        self.draw_gear(self.cv_inst, gx+25, gy-15, 38, 28, 9, -self.gear_ang*1.3, "#0284c7")
        self.draw_gear(self.cv_inst, gx+15, gy+55, 42, 32, 10, -self.gear_ang*1.2, "#15803d")
        self.cv_inst.create_text(w2//2, h2-22, text="CEO JULYANO DON • Ociogi, Brâncoveni, Olt • +40 765 706 618 • julyanodon@gmail.com", fill="#38bdf8", font=("Monospace", 8, "bold"))
        self.root.after(60, self.anima)

if __name__ == "__main__":
    root = tk.Tk(); PanoramicCockpitV20(root); root.mainloop()
