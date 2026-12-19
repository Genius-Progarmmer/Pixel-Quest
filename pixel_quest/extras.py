"""Pixel Quest extras: sound + voice, save slots, pause menu, hero switch wheel, missions with finales
(first-person shot, chase, hack), story films and a detailed look. Imported by theme.py."""
import math, random, os, json, array, threading, pygame
import game, theme
from settings import Config, chapter_for_level
G = game.Game
W, H, FW, FH, OFF = 800, 600, 800, 450, 75
PAL = [((27,20,70),(122,42,120),(57,230,208)),((42,22,32),(196,96,47),(255,209,102)),((2,3,15),(23,58,107),(125,180,255)),
       ((32,7,10),(156,42,30),(255,138,61)),((10,0,22),(59,20,102),(196,107,255))]
WHO = {"mario": "Nova", "luigi": "Eli", "princess": "Imani", "yoshi": "Rex"}
TG = ["Kingpin Voss","Razor Mina","Doc Venn","Big Halloran","Silk Raven","Captain Ash","Madame Quill","Tiger Okoro","Boss Lenz","Iron Jade"]
PL = ["market","towers","orbit docks","furnaces","network"]; PP = ["market kids","tower workers","dock medics","furnace families","trapped users"]
BOSS = ["Stop The Mask","Beat Vera Kade","Bring down Pilot Zero","Put out Forge","End Director Crane"]
ALLY = ["Tomas the vendor","Mara the mechanic","Dr. Oyelaran","Old Bao","Sana the pilot"]
BIG = ["The Mask is not beaten. He shoves you across the roof, crushes your gun under his boot, and vanishes. In the market you find Eli, free of the signal. The kids are safe, but you are unarmed.",
 "Vera Kade falls. She trained Nova and was lied to like everyone. She hands over the key to Imani's cell. Imani says the signal comes from the sky.",
 "Pilot Zero's ship burns out above the clouds. Imani shuts the dish down, and the signal returns from below. Rex, a furnace runner, offers to lead you.",
 "Forge's furnace goes cold. Rex's family is free. In the ashes Rex finds Crane's plans: the Director has moved into the network. Rex fixes your gun.",
 "Director Crane's last screen turns black. Across the city people wake up. The kids come home. Nova, Eli, Imani and Rex walk home together."]
def ttype(n): return "boss" if n % 10 == 0 else ["kill","save","escape","puzzle","kill","save","escape","puzzle","save"][n % 10 - 1]
def tg(n): return TG[(n*3 + n//10) % 10]
def mission(n):
    ch, t = chapter_for_level(n), ttype(n); v = (n*7 + ch) % 3; p, q = PL[ch], PP[ch]
    if t == "boss": return BOSS[ch]
    return {"kill": [f"Take down {tg(n)} and his crew, then stop his getaway car", f"Hunt {tg(n)} through the {p} and shoot him before he reaches the street", f"Clear {tg(n)}'s gang out of the {p}, then cut off his escape"],
     "save": [f"Rescue the {q} and drive them to safety", f"Find the {q} hiding in the {p} and get them out alive", f"Break the {q} out of the {p} and take them to the safe house"],
     "escape": [f"Get out of the {p} alive. Take everyone out and the escape is easy", f"Fight your way to the exit of the {p} before the alarm spreads", f"Make it across the rooftops of the {p} and out of sight"],
     "puzzle": [f"Reach the terminal in the {p} and hack the lock", f"Find the control room in the {p} and crack the door code", f"Get to the server in the {p} and unlock the gate"]}[t][v]
def shade(c, f): return tuple(max(0, min(255, int(v*(1+f) if f < 0 else v + (255-v)*f))) for v in c)
def wrap(font, text, width):
    lines, cur = [], ""
    for w in text.split():
        if font.size(cur + " " + w)[0] > width and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return lines + [cur]

# ---------------- sound ----------------
class Sound:
    def __init__(self):
        self.ok = False
        self.st = {"sfx": [True, .8], "mus": [True, .5], "voice": [True, 1.0]}
        try:
            with open(os.path.join(Config.save_directory, "audio.json")) as f: self.st.update(json.load(f))
            for k in self.st: self.st[k] = list(self.st[k])
        except Exception: pass
        try:
            pygame.mixer.init(22050, -16, 1, 512); self.ok = True
        except Exception: pass
        self.fx, self.mus, self.chan, self.voice = {}, {}, None, None
        try:
            import pyttsx3; self.tts = pyttsx3
        except Exception: self.tts = None
    def save(self):
        try:
            os.makedirs(Config.save_directory, exist_ok=True)
            with open(os.path.join(Config.save_directory, "audio.json"), "w") as f: json.dump(self.st, f)
        except OSError: pass
    @staticmethod
    def make(parts, vol=.3):
        buf = array.array("h"); ph = 0.0
        for f1, f2, dur, wave in parts:
            n = int(22050*dur)
            for i in range(n):
                f = f1 + (f2-f1)*i/n; ph += f/22050; x = ph % 1
                v = (1 if x < .5 else -1) if wave == "sq" else (4*abs(x-.5)-1) if wave == "tri" else random.uniform(-1, 1) if wave == "noise" else math.sin(6.283*x)
                buf.append(int(32000*vol*v*(1-i/n)))
        return pygame.mixer.Sound(buffer=buf.tobytes())
    def play(self, name):
        if not self.ok or not self.st["sfx"][0]: return
        defs = {"shoot": [(900,200,.12,"sq"),(1500,300,.05,"noise")], "kunai": [(500,1300,.12,"tri")], "knife": [(2500,800,.14,"noise")],
                "hurt": [(220,70,.25,"sq")], "hit": [(800,300,.05,"noise")], "die": [(420,60,.4,"sq")], "jump": [(300,720,.12,"sq")],
                "enemy": [(500,150,.1,"sq")], "missile": [(110,40,.4,"sq"),(300,100,.2,"noise")], "switch": [(200,900,.25,"sin")],
                "win": [(523,523,.15,"tri"),(659,659,.15,"tri"),(784,784,.15,"tri"),(1047,1047,.3,"tri")], "fail": [(392,350,.2,"sq"),(330,300,.2,"sq"),(262,230,.3,"sq")]}
        if name not in self.fx: self.fx[name] = self.make(defs[name], .25)
        self.fx[name].set_volume(self.st["sfx"][1]); self.fx[name].play()
    def music(self, ch):
        if not self.ok: return
        if not self.st["mus"][0]:
            if self.chan: self.chan.stop(); self.chan = None
            self.cur = None; return
        if getattr(self, "cur", None) == ch and self.chan and self.chan.get_busy():
            self.chan.set_volume(self.st["mus"][1]); return
        if ch not in self.mus:
            root = [110,123,98,104,92][ch]; sc = [[0,3,7,10],[0,2,7,9],[0,5,7,12],[0,1,5,8],[0,3,6,10]][ch]; parts = []
            for s in range(16):
                f = root*2**(sc[(s*3 + s//4) % 4]/12)*2; parts += [(f, f, .22, "tri"), (f*2, f*2, .1, "sq")]
            self.mus[ch] = self.make(parts, .08)
        self.cur = ch; self.chan = self.mus[ch].play(-1); self.chan.set_volume(self.st["mus"][1])
    def say(self, text):
        if not (self.tts and self.st["voice"][0]): return
        def talk():
            try:
                e = self.tts.init(); e.setProperty("volume", self.st["voice"][1]); e.setProperty("rate", 175); e.say(text); e.runAndWait()
            except Exception: pass
        threading.Thread(target=talk, daemon=True).start()
snd = Sound()

# ---------------- drawing helpers (films and minigames are drawn on a 800x450 surface) ----------------
def rect(s, c, x, y, w, h): pygame.draw.rect(s, c, (int(x), int(y), max(1, int(w)), max(1, int(h))))
def person(s, x, y, h, d, ph, coat, hair, trim=(57,230,208), skin=(232,179,143), face=True, long=False):
    k, f, sw = h/40, (-1 if d < 0 else 1), math.sin(ph)*5
    def R(dx, dy, w, hh, c): rect(s, c, x + (dx if f > 0 else -dx - w)*k, y + dy*k, w*k, hh*k + 1)
    pygame.draw.ellipse(s, (14,10,30), (x - 15*k, y - 3*k, 30*k, 7*k))
    R(-8+sw, -14, 7, 11, (43,51,88)); R(2-sw, -14, 7, 11, (35,42,73))
    R(-9+sw, -4, 10, 4, (18,16,28)); R(1-sw, -4, 10, 4, (12,11,20)); R(-9+sw, -1, 10, 1.5, trim); R(1-sw, -1, 10, 1.5, trim)
    R(5, -28, 5, 13, shade(coat, -.35)); R(-10, -30, 20, 18, coat); R(-10, -30, 6, 18, shade(coat, .18)); R(5, -30, 5, 18, shade(coat, -.28))
    R(-10, -31, 20, 3, shade(coat, .3)); R(-10, -16, 20, 3, (20,18,31)); R(-2, -16, 5, 3, (255,209,102)); R(-13, -28, 5, 13, shade(coat, .05)); R(-13, -17, 5, 3, (20,18,31))
    cx, cy = x + 0*k, y - 37*k
    if not face:
        pygame.draw.circle(s, (7,7,12), (int(cx), int(cy)), int(8.5*k)); R(-4, -38, 9, 2, (255,34,68))
    else:
        pygame.draw.circle(s, skin, (int(cx), int(cy)), max(2, int(7.5*k))); R(1, -38, 4, 2.5, (255,255,255)); R(3, -38, 2, 2.5, (20,18,31))
        R(-8, -45, 16, 6, hair); R(-9, -42, 5, 16 if long else 6, hair); R(1, -40, 8, 2, trim)
CC = [((255,122,47),(36,26,48)), ((31,165,140),(17,17,17)), ((139,92,246),(207,214,230)), ((255,214,10),(217,45,91))]
def hero(s, x, y, h=60, d=1, ph=0): person(s, x, y, h, d, ph, CC[0][0], CC[0][1], long=True)
def kid(s, x, y, i, ph=0): person(s, x, y, 30, 1, ph, [(204,153,102),(153,204,102),(102,153,204)][i % 3], (34,34,34))
_sk = {}
def city(s, pi, night, scroll=0):
    p = PAL[pi]
    for y in range(0, FH, 3):
        t = y/FH; rect(s, tuple(int(p[0][i] + (p[1][i]-p[0][i])*t) for i in range(3)), 0, y, FW, 3)
    if night: o = pygame.Surface((FW, FH)); o.set_alpha(int(255*night)); o.fill((0,0,12)); s.blit(o, (0, 0))
    pygame.draw.circle(s, (230,235,250), (660, 80), 26)
    if pi not in _sk:
        r = random.Random(pi*77 + 5); _sk[pi] = [[(x, w, h, [(r.random(), r.random(), r.random() < .3) for _ in range(8)]) for x, w, h in
            ((xx, r.randint(50, 110), (90 if l else 150) + r.randint(0, 110 if l else 170)) for xx in range(-20, 860, 70))] for l in (0, 1)]
    for l in (0, 1):
        for x, w, h, wins in _sk[pi][l]:
            bx, by = x - scroll*(.5 if l else .2), 380 - h; rect(s, (11,8,32) if l else (22,16,51), bx, by, w, h + 80)
            for a, b, lit in wins:
                if lit or night > .3: rect(s, p[2] if lit else (255,209,102), bx + 6 + a*(w-18), by + 10 + b*(h-24), 6, 4)
    for x, y, c in ((90, 250, (255,79,139)), (340, 230, (57,230,208)), (560, 262, (255,209,102))): rect(s, c, ((x - scroll*.8) % 900) - 60, y, 46, 7)
def gnd(s): rect(s, (14,10,31), 0, 380, FW, 70); rect(s, (57,230,208), 0, 380, FW, 3)
def wheel(s, x, y, r, a): pygame.draw.circle(s, (17,17,17), (int(x), int(y)), r); pygame.draw.line(s, (57,230,208), (x, y), (x + math.cos(a)*r, y + math.sin(a)*r), 2)
def veh(s, t, x, y, col, a):
    pygame.draw.ellipse(s, (10,8,22), (x - 55, y - 5, 110, 12))
    if t == "moto": wheel(s, x-24, y-10, 10, a); wheel(s, x+24, y-10, 10, a); rect(s, col, x-22, y-26, 46, 8); person(s, x-2, y-18, 40, 1, 0, CC[0][0], CC[0][1])
    elif t == "bus":
        rect(s, col, x-80, y-56, 160, 44, ); [rect(s, (159,255,255), x-70+i*25, y-48, 16, 14) for i in range(6)]; wheel(s, x-50, y-10, 12, a); wheel(s, x+50, y-10, 12, a)
    elif t == "truck": rect(s, (201,201,212), x-90, y-60, 120, 48); rect(s, col, x+30, y-46, 50, 34); rect(s, (159,255,255), x+50, y-42, 22, 14); [wheel(s, x+o, y-10, 12, a) for o in (-60, 0, 55)]
    else:
        rect(s, col, x-44, y-27, 88, 18); rect(s, shade(col, .35), x-44, y-27, 88, 4); rect(s, col, x-24, y-44, 48, 18); rect(s, (159,255,255), x-18, y-41, 36, 12)
        rect(s, (255,243,160), x+40, y-23, 6, 6); rect(s, (255,34,68), x-46, y-23, 5, 6); rect(s, (57,230,208), x-36, y-10, 72, 2); wheel(s, x-27, y-10, 10, a); wheel(s, x+27, y-10, 10, a)
def boom(s, x, y, p):
    if p > 0: pygame.draw.circle(s, (255, int(200 - p*150), 40), (int(x), int(y - 30)), int(20 + p*90)); pygame.draw.circle(s, (255,255,255), (int(x), int(y - 30)), int(10 + p*40*(1-p)))
VC = [(217,45,91),(31,165,140),(255,209,102),(139,92,246)]
def drive(v, cap, ch, d=5, kids=0): return (d, cap, lambda s, p, t: (city(s, ch, .15, p*260), gnd(s), veh(s, v, -120 + p*1040, 380, VC[ch % 4], t*14), [kid(s, -160 + p*1040 + i*14, 330, i) for i in range(min(kids, 5))]))
def jump(v, cap, ch):
    def a(s, p, t):
        city(s, ch, .15, 200); gnd(s); vx = 120 + p*760; veh(s, v, vx, 380, VC[ch % 4], t*14)
        if p < .4: hero(s, vx, 336, 50)
        else:
            q = min(1, (p - .4)/.25); hero(s, vx - q*160, min(380, 380 - math.sin(q*3.14)*80 - (1-q)*44), 60, 1, q*9)
        if p > .72: boom(s, vx + 80, 380, (p - .72)/.28)
    return (5, cap, a)
def stopped(ch, nm):
    def a(s, p, t):
        city(s, ch, .15, p*60); gnd(s); x = -100 + math.sin(min(1, p*1.3)*1.57)*640; veh(s, "car", x, 380, (217,45,91), t*14*(1 - min(1, p*1.3))); hero(s, min(300, 40 + p*400), 380, 64, 1, t*7)
    return (5, f"The driver slumps. The car rolls to a stop. {nm} is finished.", a)
def foot(ch): return (4, "No ride this time. You continue on foot.", lambda s, p, t: (city(s, ch, .1, p*120), gnd(s), hero(s, 140 + p*500, 380, 64, 1, t*7)))
def steal(ch, nm): return (4, f"{nm} jumps into a car with his gunman and floors it!", lambda s, p, t: (city(s, ch, .3, 60), gnd(s), person(s, 300, 380, 64, 1, 0, (139,30,69), (34,34,34)), veh(s, "car", 500 + p*400, 380, (217,45,91), t*20), hero(s, 180, 380, 64)))
def shot_car(v, ch):
    def a(s, p, t):
        city(s, ch, .4, 100); gnd(s); veh(s, v, -120 + min(p, .6)*1100, 380, VC[ch % 4], t*14)
        if .55 < p < .65: pygame.draw.line(s, (255,51,85), (780, 200), (540, 350), 3)
        if p > .6: boom(s, 540, 380, (p - .6)/.4)
    return (4, "Someone shoots the vehicle... the people were not safe.", a)
def plain(cap, ch, d=3): return (d, cap, lambda s, p, t: (city(s, ch, .4, 60), gnd(s)))
INTRO = [(6, "2140. Neon Market. The city never sleeps.", lambda s, p, t: (city(s, 0, .1, p*60), gnd(s), [person(s, 120 + i*140 - p*40, 380, 50, 1, t*5 + i, (85,90,122), (34,34,34)) for i in range(5)])),
 (6, "Nova fixes machines for a living. Her little brother Eli helps at the stall.", lambda s, p, t: (city(s, 0, .1, 40), gnd(s), hero(s, 300 + p*80, 380, 64, 1, t*6), person(s, 250 + p*80, 380, 44, 1, t*6, *CC[1]))),
 (6, "Then, one night, a strange signal started.", lambda s, p, t: (city(s, 0, .35 + p*.3, 40), gnd(s), pygame.draw.polygon(s, (120, 40, 80), [(380, 0), (420, 0), (640, 380), (160, 380)]), hero(s, 300, 380, 64), person(s, 250, 380, 44, 1, 0, *CC[1]))),
 (6, "A pulse from Crane Tower. Everyone who hears it stops thinking for themselves.", lambda s, p, t: (city(s, 0, .6, 40), gnd(s), rect(s, (10,8,24), 590, 60, 20, 320), rect(s, (255,34,68), 560, 60, 80, 10), [person(s, 80 + i*100, 380, 50, 1, 0, (85,90,122), (34,34,34)) for i in range(6)])),
 (6, "The kids were the first to go. They walked into the night without a word.", lambda s, p, t: (city(s, 0, .6, 40), gnd(s), [kid(s, 100 + i*60 + p*500, 380, i, t*7 + i) for i in range(6)])),
 (7, "Eli stopped. He turned. He followed them. Nova ran, but she was too late.", lambda s, p, t: (city(s, 0, .6, 40), gnd(s), person(s, 500 + p*250, 380, 44, 1, t*6, *CC[1]), hero(s, 120 + p*300, 380, 64, 1, t*9))),
 (7, "On a rooftop stood a man in a black mask. Nobody has ever seen his face.", lambda s, p, t: (city(s, 0, .7, 40), gnd(s), rect(s, (11,8,32), 450, 300, 300, 80), person(s, 600, 300, 76, -1, 0, (13,13,20), (0,0,0), face=False), [kid(s, 500 + i*40, 300, i) for i in range(4)])),
 (6, "The police are already under the signal. Nobody else is coming. Only Nova.", lambda s, p, t: (city(s, 0, .7, 40), gnd(s), hero(s, 400, 380, 70))),
 (7, "But others are hiding in the dark. Imani, who knows the signal. Rex, who knows the furnaces.", lambda s, p, t: (city(s, 0, .7, 40), gnd(s), [person(s, 250 + i*150, 380, 60, 1, 0, (42,42,68), (34,34,34)) for i in range(3)])),
 (7, "Director Crane wants one signal for the whole city, and one voice that everybody obeys.", lambda s, p, t: (city(s, 1, .5, 40), rect(s, (10,8,24), 390, 60, 20, 320), person(s, 400, 120, 50, 1, 0, (242,242,242), (20,19,31)))),
 (7, "Five districts. Five guardians. One tower. This is how Nova gets her brother back.", lambda s, p, t: (city(s, 2, .2, p*80), gnd(s), hero(s, 200 + p*400, 380, 70, 1, t*8), person(s, 140 + p*400, 380, 48, 1, t*8, *CC[1]))),
 (8, "", lambda s, p, t: (city(s, 0, .2, 0), gnd(s), hero(s, 400, 380, 70)))]

# ---------------- minigames ----------------
class Aim:
    title = "Move the mouse and click"
    def __init__(s, ch, nm, hot): s.ch, s.nm, s.hot, s.t, s.hit, s.cool, s.tx, s.res = ch, nm, hot, 0.0, False, 0, 80, None; s.ty, s.mouse, s.flash = 292, (400, 225), False; s.hint = "Shoot the DRIVER to stop the car. You have 3 seconds"; s.name = "STOP " + nm.upper() + "!"
    def step(s, dt, mouse, click, keys):
        s.t += dt; s.mouse = mouse
        s.tx = s.tx if s.hit else 80 + s.t*250; s.ty = 292 + (0 if s.hit else math.sin(s.t*5)*6); s.cool -= 1; s.flash = False
        if s.hot and s.t > .9: s.res = "dead"; return "dead"
        if click and s.cool <= 0 and not s.hot:
            s.cool, s.flash = 20, True
            if math.hypot(mouse[0] - (s.tx + 22), mouse[1] - (s.ty - 50)) < 30: s.hit = True; snd.play("shoot"); return True
            snd.play("shoot")
        if s.t > 3 or s.tx > 880: return False
    def draw(s, f):
        city(f, s.ch, 0, s.t*60); rect(f, (14,10,31), 0, 330, FW, 120); rect(f, (57,230,208), 0, 330, FW, 3)
        tx, ty = s.tx, s.ty; pygame.draw.ellipse(f, (10,8,22), (tx - 90, ty + 12, 180, 20))
        rect(f, (217,45,91), tx-78, ty-32, 156, 42); rect(f, (255,106,141), tx-78, ty-32, 156, 8); rect(f, (179,32,80), tx-44, ty-68, 92, 38); rect(f, (126,231,245), tx-38, ty-62, 80, 26); rect(f, (217,45,91), tx-2, ty-64, 4, 32)
        rect(f, (255,243,160), tx+72, ty-24, 8, 7); rect(f, (255,34,68), tx-80, ty-24, 6, 7); rect(f, (57,230,208), tx-60, ty+10, 120, 3)
        for x, mask in ((tx-16, True), (tx+22, False)):
            pygame.draw.circle(f, (11,11,18) if mask else (232,179,143), (int(x), int(ty-50)), 13)
            rect(f, (255,34,68) if mask else (20,18,31), x-8, ty-53 if mask else ty-66, 16, 3 if mask else 8)
        for o in (-46, 46): pygame.draw.circle(f, (17,17,17), (int(tx+o), int(ty+10)), 17); pygame.draw.circle(f, (57,230,208), (int(tx+o), int(ty+10)), 6)
        if s.hot and s.t > .5:
            o = pygame.Surface((FW, FH)); o.set_alpha(50 + int(30*math.sin(s.t*30))); o.fill((255,0,40)); f.blit(o, (0, 0))
        mx, my = s.mouse; pygame.draw.circle(f, (255,51,85), (int(mx), int(my)), 22, 2); pygame.draw.line(f, (255,51,85), (mx-34, my), (mx+34, my), 2); pygame.draw.line(f, (255,51,85), (mx, my-34), (mx, my+34), 2)
        rect(f, (0,0,0), 250, 420, 300, 10); rect(f, (255,51,85) if s.t > 2 else (57,230,208), 250, 420, 300*max(0, 1 - s.t/3), 10)
        if s.flash: f.fill((255,255,255))
class Chase:
    title = "Steer with A / D or the mouse"
    def __init__(s, ch): s.ch, s.px, s.hp, s.sh, s.nx, s.t, s.hint, s.name = ch, 400, 3, [], .5, 0.0, "Dodge the shots until you are far away", "CHASE!"
    def step(s, dt, mouse, click, keys):
        s.t += dt
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: s.px -= 380*dt
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]: s.px += 380*dt
        else: s.px += (mouse[0] - s.px)*min(1, dt*6)
        s.px = max(240, min(560, s.px)); s.nx -= dt
        if s.nx <= 0: s.nx = .55 + random.random()*.5; s.sh.append([random.choice((290, 400, 510)), 0.0, False]); snd.play("enemy")
        for q in s.sh:
            q[1] += dt*.9
            if q[1] > .88 and not q[2] and abs(q[0] - s.px) < 45: q[2] = True; s.hp -= 1; snd.play("hurt")
        s.sh = [q for q in s.sh if q[1] < 1]
        if s.hp <= 0: return False
        if s.t >= 15: return True
    def draw(s, f):
        p = PAL[s.ch]; f.fill(p[1]); rect(f, p[0], 0, 0, FW, 150); pygame.draw.polygon(f, (26,22,48), [(340, 150), (460, 150), (800, 450), (0, 450)])
        for i in range(8):
            z = (i/8 + s.t*.8) % 1; rect(f, (255,209,102), 400 - (2 + z*8)/2, 150 + z*z*300, 2 + z*8, 10 + z*30)
        for x, z, _ in s.sh: w = 6 + z*30; rect(f, (255,51,85), 400 + (x - 400)*z - w/2, 150 + z*z*270, w, w*1.4)
        rect(f, (217,45,91), s.px-34, 380, 68, 34); rect(f, (255,34,68), s.px-28, 386, 14, 8); rect(f, (255,34,68), s.px+14, 386, 14, 8); rect(f, (159,32,64), s.px-20, 366, 40, 16)
        rect(f, (0,0,0), 250, 420, 300, 10); rect(f, (57,230,208), 250, 420, 300*min(1, s.t/15), 10)
class Hack:
    def __init__(s, ch, who):
        s.ch, s.len = ch, 3 + ch; s.seq = [random.randrange(4) for _ in range(s.len)]; s.inp, s.tries, s.t, s.phase = [], 3, 0.0, "show"
        s.name, s.hint = f"HACK THE LOCK: {who} is sending the code", "Watch the pads, then repeat them. Click or press 1 to 4. Tries: 3"
    def step(s, dt, mouse, click, keys, pressed=()):
        s.t += dt
        if s.phase == "show" and s.t*1.4 >= s.len: s.phase, s.inp = "in", []
        if s.phase == "in":
            pick = next((k - pygame.K_1 for k in pressed if pygame.K_1 <= k <= pygame.K_4), -1)
            if click:
                for i in range(4):
                    if 170 + i*130 < mouse[0] < 280 + i*130 and 150 < mouse[1] < 260: pick = i
            if pick >= 0:
                if pick == s.seq[len(s.inp)]:
                    s.inp.append(pick)
                    if len(s.inp) == s.len: return True
                else:
                    s.tries -= 1
                    if s.tries <= 0: return False
                    s.phase, s.t = "show", 0.0
    def draw(s, f):
        f.fill((7,16,28)); C = [(255,79,139), (57,230,208), (255,209,102), (125,180,255)]; i = int(s.t*1.4)
        lit = s.seq[i] if s.phase == "show" and i < s.len and (s.t*1.4) % 1 < .7 else -1
        fnt = pygame.font.Font(None, 28)
        for k in range(4):
            x = 170 + k*130; rect(f, C[k] if lit == k else (29,42,61), x, 150, 110, 110); pygame.draw.rect(f, C[k], (x, 150, 110, 110), 2); f.blit(fnt.render(str(k+1), True, (255,255,255)), (x + 50, 195))
        f.blit(fnt.render(f"Entered {len(s.inp)} / {s.len}   Tries left {s.tries}", True, (255,255,255)), (270, 300))
VEHS = ["car", "moto", "bus", "truck"]
def finale(self, n):
    ch, T = chapter_for_level(n), ttype(n); left = any(e.alive for e in self.level[1]); rnd = random.choice
    if T == "kill":
        nm = tg(n); yield "film", [steal(ch, nm)]
        res = yield "mini", Aim(ch, nm, left)
        if res == "dead": return "dead"
        if not res: yield "film", [plain(f"{nm} got away. Try the mission again.", ch)]; return False
        yield "film", [stopped(ch, nm), foot(ch)]; self.clue = f"{nm} dropped a phone with a map of the next district."; return True
    if T == "save":
        k = 1 + (n*7) % 8; v = "truck" if k > 6 else "bus" if k > 3 else "car"
        if left: yield "film", [drive(v, f"You load everyone into the {v}...", ch, 3, k), shot_car(v, ch)]; return False
        who = ALLY[len(self.allies) % 5]
        yield "film", [drive(v, f"{k} people climb into the {v}. You drive them to safety.", ch, 5, k), drive(v, f"You drop them off. {who} says thank you.", ch, 4, 0)]
        self.allies.append(who); v2 = rnd([x for x in VEHS if x != v])
        yield "film", [drive(v2, f"You take a {'motorcycle' if v2 == 'moto' else v2} for the next job.", ch, 4), jump(v2, "You jump off. It blows.", ch)]
        self.clue = f"{who} will remember this."; return True
    if T == "escape":
        v = rnd(["car", "moto"])
        if not left:
            yield "film", [drive(v, "Everyone is down. You take a ride and leave easily.", ch, 5), jump(v, "You jump off before it blows.", ch)]; self.clue = "Nobody followed you."; return True
        res = yield "mini", Chase(ch)
        if not res: yield "film", [plain("They caught you. Try the mission again.", ch)]; return False
        yield "film", [jump(v, "You lose them, jump off, and the vehicle blows.", ch)]; self.clue = "They are still looking for you."; return True
    if T == "puzzle":
        who = self.allies[-1] if self.allies else "Eli"
        res = yield "mini", Hack(ch, who)
        if not res: return False
        self.eli = (f"{who} says: the lock is open. Go!", 240); self.clue = f"{who} helped you open it."; return True
    return True

# ---------------- films, scripts, minigame runner ----------------
def start_film(self, scenes, after, say=False):
    self.film = {"sc": scenes, "i": 0, "t": 0.0, "after": after, "say": say, "last": -1}; self.state = "film"
def end_film(self):
    after = self.film["after"]; self.film = None; self.state = "playing"; after()
def film_step(self):
    f = self.film
    for e in self._events():
        if (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE)) or e.type == pygame.MOUSEBUTTONDOWN: end_film(self); return
    f["t"] += 1/60
    while f["i"] < len(f["sc"]) and f["t"] >= f["sc"][f["i"]][0]: f["t"] -= f["sc"][f["i"]][0]; f["i"] += 1
    if f["i"] >= len(f["sc"]): end_film(self)
def film_draw(self):
    f = self.film
    if not f: return
    d, cap, fn = f["sc"][min(f["i"], len(f["sc"]) - 1)]; fs = pygame.Surface((FW, FH)); fn(fs, min(1, f["t"]/d), f["t"])
    rect(fs, (0,0,0), 0, 0, FW, 34); rect(fs, (0,0,0), 0, FH - 62, FW, 62)
    font = pygame.font.Font(None, 24); shown = cap[:int(f["t"]*30)] if cap else ""
    for k, line in enumerate(wrap(font, shown, 760)[:3]): fs.blit(font.render(line, True, (255,255,255)), (20, FH - 56 + k*19))
    fade = min(f["t"], d - f["t"], .6)/.6
    if fade < 1: o = pygame.Surface((FW, FH)); o.set_alpha(int(255*(1 - fade))); fs.blit(o, (0, 0))
    fs.blit(pygame.font.Font(None, 20).render("Skip: Enter or click", True, (200,200,200)), (FW - 150, 10))
    self.screen.fill((0,0,0)); self.screen.blit(fs, (0, OFF))
    if f["say"] and f["i"] != f["last"]: f["last"] = f["i"]; snd.say(cap)
def script_next(self, val):
    try: kind, a = self.script.send(val)
    except StopIteration as e: self.script = None; self.script_end(e.value); return
    if kind == "film": start_film(self, a, lambda: script_next(self, None), say=True)
    else: self.mini, self.mini_wait, self.state = a, 0, "mini"
def run_script(self, gen, end): self.script, self.script_end = gen, end; script_next(self, None)
def mini_step(self):
    keys = pygame.key.get_pressed(); mx, my = pygame.mouse.get_pos(); click, pressed = False, []
    for e in self._events():
        if e.type == pygame.MOUSEBUTTONDOWN: click = True
        if e.type == pygame.KEYDOWN: pressed.append(e.key)
    if self.mini_wait:
        self.mini_wait -= 1
        if self.mini_wait == 0: script_next(self, self.mini_res)
        return
    m = self.mini; args = (1/60, (mx, my - OFF), click, keys)
    r = m.step(*args, pressed) if isinstance(m, Hack) else m.step(*args)
    if r is not None: self.mini_res, self.mini_wait = r, 40
def mini_draw(self):
    m = self.mini; fs = pygame.Surface((FW, FH)); m.draw(fs)
    font = pygame.font.Font(None, 34); t = font.render(m.name, True, (255,255,255)); fs.blit(t, (400 - t.get_width()//2, 12))
    h = pygame.font.Font(None, 22).render(m.hint, True, (255,255,255)); fs.blit(h, (400 - h.get_width()//2, 42))
    if self.mini_wait:
        txt = {True: "SUCCESS", False: "FAILED", "dead": "YOU WERE SHOT"}[self.mini_res]; big = pygame.font.Font(None, 80).render(txt, True, (57,230,208) if self.mini_res is True else (255,51,85)); fs.blit(big, (400 - big.get_width()//2, 200))
    self.screen.fill((0,0,0)); self.screen.blit(fs, (0, OFF))
def restart_level(self):
    lives = self.mario.lives; self._load_level(self.current_level); self.mario.lives = lives; self.state = "playing"

base_next = G._next_level
def next_level(self):
    n = self.current_level
    def finished(ok):
        if ok == "dead": self.state = "playing"; self._lose_life(); snd.play("fail"); return
        if not ok: snd.play("fail"); restart_level(self); return
        snd.play("win"); ch = chapter_for_level(n); big = n % 10 == 0
        story = BIG[ch] if big else f"{mission(n)}. Done. {getattr(self, 'clue', '')}"
        sc = [(4, f"MISSION {n} COMPLETE: {mission(n)}", lambda s, p, t: (city(s, ch, .1, 60), gnd(s), hero(s, 300, 380, 64), [kid(s, 320 + min(1, p*1.5)*(i*30 + 30), 380, i) for i in range(4)] if not big else None)),
              (10 if big else 6, story, lambda s, p, t: (city(s, ch, .25, 80), gnd(s), hero(s, 300 + p*60, 380, 64, 1, t*4)))]
        start_film(self, sc, lambda: base_next(self), say=True)
    if ttype(n) == "boss": finished(True)
    else: self.state = "playing"; run_script(self, finale(self, n), finished)
G._next_level = next_level

# ---------------- save slots, menu, pause, settings, switch wheel ----------------
def slot_path(i): return os.path.join(Config.save_directory, f"slot{i+1}.json")
def slot_info(i):
    try:
        with open(slot_path(i), encoding="utf-8") as f: d = json.load(f)
        return d if 1 <= d["level"] <= Config.max_levels else None
    except Exception: return None
def any_slot(): return any(slot_info(i) for i in range(3))
def menu_options(self):
    o = ["New Game"] + (["Load Game"] if any_slot() else [])
    if game.debug_password() is not None: o.append("Debug")
    return o + ["Sound", "Quit"]
def build_menu(self): self.menu_options = menu_options(self); self.selected_index = 0
G._build_menu = build_menu
def choose_menu(self, opt):
    if opt in ("New Game", "Load Game"): self.slot_mode, self.slot_idx, self.state = ("new" if opt == "New Game" else "load"), 0, "slots"
    elif opt == "Debug": self._open_debug_password()
    elif opt == "Sound": self.settings_back, self.state, self.set_idx = "menu", "settings", 0
    else: self.running = False
def handle_menu(self):
    for e in self._events():
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w): self.selected_index = (self.selected_index - 1) % len(self.menu_options)
            elif e.key in (pygame.K_DOWN, pygame.K_s): self.selected_index = (self.selected_index + 1) % len(self.menu_options)
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE): choose_menu(self, self.menu_options[self.selected_index]); return
        elif e.type == pygame.MOUSEBUTTONDOWN:
            for i, o in enumerate(self.menu_options):
                if abs(e.pos[1] - (296 + i*58)) < 24 and abs(e.pos[0] - 400) < 150: self.selected_index = i; choose_menu(self, o); return
G.handle_menu = handle_menu
def slots_step(self):
    for e in self._events():
        act = None
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE: self.state = "menu"; self._build_menu(); return
            elif e.key in (pygame.K_UP, pygame.K_w): self.slot_idx = (self.slot_idx - 1) % 3
            elif e.key in (pygame.K_DOWN, pygame.K_s): self.slot_idx = (self.slot_idx + 1) % 3
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE): act = "go"
            elif e.key in (pygame.K_DELETE, pygame.K_d): act = "del"
        elif e.type == pygame.MOUSEBUTTONDOWN:
            for i in range(3):
                if 100 + i*130 < e.pos[1] < 220 + i*130 and 80 < e.pos[0] < 720: self.slot_idx = i; act = "del" if e.pos[0] > 620 and slot_info(i) else "go"
        i = self.slot_idx
        if act == "del" and slot_info(i):
            try: os.remove(slot_path(i))
            except OSError: pass
        elif act == "go":
            if self.slot_mode == "load" and not slot_info(i): continue
            Config.save_file_path = slot_path(i); snd.play("switch")
            if self.slot_mode == "new": self.new_game()
            else: self.continue_game()
            return
def slots_draw(self):
    self.draw_menu(); o = pygame.Surface((W, H)); o.set_alpha(215); o.fill((8,6,22)); self.screen.blit(o, (0, 0))
    t = self.font_large.render("NEW GAME: choose a slot" if self.slot_mode == "new" else "LOAD GAME", True, (57,230,208)); self.screen.blit(t, (W//2 - t.get_width()//2, 30))
    for i in range(3):
        d = slot_info(i); r = pygame.Rect(80, 100 + i*130, 640, 120); on = i == self.slot_idx
        pygame.draw.rect(self.screen, (26,21,54), r, border_radius=10); pygame.draw.rect(self.screen, (255,209,102) if on else (57,230,208), r, 3, border_radius=10)
        if d:
            pct = round(((d["level"] - 1) + (.5 if d.get("checkpoint") else 0))/Config.max_levels*100)
            self.screen.blit(self.font_medium.render(f"SLOT {i+1}   {pct}% complete", True, (255,255,255)), (100, r.y + 10))
            for k, line in enumerate(wrap(self.font_extra_small, f"Mission {d['level']}: {mission(d['level'])}", 560)[:2]): self.screen.blit(self.font_extra_small.render(line, True, (200,230,255)), (100, r.y + 52 + k*20))
            self.screen.blit(self.font_extra_small.render(f"Lives {d['lives']}   {d.get('timestamp', '')}", True, (150,150,180)), (100, r.y + 94))
            self.screen.blit(self.font_extra_small.render("D = delete", True, (255,79,139)), (630, r.y + 94))
        else: self.screen.blit(self.font_medium.render(f"SLOT {i+1}   Empty", True, (150,150,180)), (100, r.y + 40))
    h = self.font_extra_small.render("Up/Down choose   Enter select   D delete   Esc back" + ("   (a full slot is overwritten)" if self.slot_mode == "new" else ""), True, (200,200,220)); self.screen.blit(h, (W//2 - h.get_width()//2, 560))
def set_rows(): return [("sfx", "Game sounds (jump, shots, hits)"), ("mus", "Music"), ("voice", "Eli's voice (needs pyttsx3)")]
def settings_step(self):
    for e in self._events():
        if e.type == pygame.KEYDOWN:
            k = set_rows()[self.set_idx][0]
            if e.key == pygame.K_ESCAPE: snd.save(); self.state = self.settings_back; self.settings_back == "menu" and self._build_menu(); return
            elif e.key in (pygame.K_UP, pygame.K_w): self.set_idx = (self.set_idx - 1) % 3
            elif e.key in (pygame.K_DOWN, pygame.K_s): self.set_idx = (self.set_idx + 1) % 3
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE): snd.st[k][0] = not snd.st[k][0]
            elif e.key == pygame.K_RIGHT and snd.st[k][0]: snd.st[k][1] = min(1, snd.st[k][1] + .1)
            elif e.key == pygame.K_LEFT and snd.st[k][0]: snd.st[k][1] = max(0, snd.st[k][1] - .1)
            if k == "sfx": snd.play("jump")
        elif e.type == pygame.MOUSEBUTTONDOWN:
            for i, (k, _) in enumerate(set_rows()):
                y = 170 + i*110
                if y < e.pos[1] < y + 40 and 560 < e.pos[0] < 700: snd.st[k][0] = not snd.st[k][0]
                elif y + 50 < e.pos[1] < y + 80 and 200 < e.pos[0] < 600 and snd.st[k][0]: snd.st[k][1] = (e.pos[0] - 200)/400
    snd.music(chapter_for_level(self.current_level) if self.mario else 0)
def settings_draw(self):
    self.draw_menu() if self.settings_back == "menu" else self.draw_play(); o = pygame.Surface((W, H)); o.set_alpha(225); o.fill((8,6,22)); self.screen.blit(o, (0, 0))
    self.screen.blit(self.font_large.render("SOUND", True, (57,230,208)), (330, 40))
    self.screen.blit(self.font_extra_small.render("Turn a channel ON to change its volume. Up/Down, Enter on/off, Left/Right volume, Esc done.", True, (200,200,220)), (110, 110))
    for i, (k, label) in enumerate(set_rows()):
        y = 170 + i*110; on = snd.st[k][0]; r = pygame.Rect(180, y - 10, 540, 100)
        pygame.draw.rect(self.screen, (26,21,54), r, border_radius=10); pygame.draw.rect(self.screen, (255,209,102) if i == self.set_idx else (57,230,208), r, 3, border_radius=10)
        self.screen.blit(self.font_small.render(label, True, (255,255,255)), (200, y + 5))
        b = pygame.Rect(560, y, 130, 36); pygame.draw.rect(self.screen, (57,230,208) if on else (255,79,139), b, border_radius=8); t = self.font_small.render("ON" if on else "OFF", True, (8,6,22)); self.screen.blit(t, t.get_rect(center=b.center))
        if on: pygame.draw.rect(self.screen, (60,60,90), (200, y + 58, 400, 8)); pygame.draw.rect(self.screen, (57,230,208), (200, y + 58, 400*snd.st[k][1], 8)); pygame.draw.circle(self.screen, (255,255,255), (int(200 + 400*snd.st[k][1]), y + 62), 9)
PAUSE = [("Resume", "Esc"), ("Change hero", "T"), ("Restart level", "R"), ("Save game", "S"), ("Save and quit", "Q"), ("Quit without saving", "X"), ("Sound settings", "O")]
def pause_do(self, i):
    if self.debug_active and PAUSE[i][1] in "SQX": self._debug_return("LEFT LEVEL " + str(self.current_level)); return
    k = PAUSE[i][1]
    if k == "Esc": self._resume()
    elif k == "T": self._resume(); self._cycle_character()
    elif k == "R": restart_level(self)
    elif k == "S": self.pause_message = "GAME SAVED" if self._save_progress() else "SAVE FAILED - your progress was NOT saved!"
    elif k == "Q":
        if not self._save_progress(): self.pause_message = "SAVE FAILED - your progress was NOT saved!"; return
        self._trigger_fall("SAVED!", game.yellow, "menu", "Made by Mehrsam"); self._build_menu()
    elif k == "X": self.confirm_quit = True
    elif k == "O": self.settings_back, self.state, self.set_idx = "paused", "settings", 0
def handle_pause(self):
    for e in self._events():
        if getattr(self, "confirm_quit", False):
            if e.type == pygame.KEYDOWN and e.key == pygame.K_y: self.confirm_quit = False; self.state = "menu"; self._build_menu(); return
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_n, pygame.K_ESCAPE): self.confirm_quit = False
            continue
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_RETURN: self._resume(); return
            for i, (_, key) in enumerate(PAUSE):
                if e.key == (pygame.K_ESCAPE if key == "Esc" else getattr(pygame, "K_" + key.lower())): pause_do(self, i); return
        elif e.type == pygame.MOUSEBUTTONDOWN:
            for i in range(len(PAUSE)):
                if abs(e.pos[1] - (250 + i*40)) < 18 and abs(e.pos[0] - 400) < 150: pause_do(self, i); return
G.handle_pause = handle_pause
def draw_pause(self):
    self.draw_play(); o = pygame.Surface((W, H)); o.set_alpha(185); o.fill((0,0,0)); self.screen.blit(o, (0, 0))
    t = self.font_large.render("PAUSED", True, (255,255,255)); self.screen.blit(t, (W//2 - t.get_width()//2, 40))
    m = self.font_extra_small.render(f"MISSION {self.current_level}: {mission(self.current_level)}"[:90], True, (57,230,208)); self.screen.blit(m, (W//2 - m.get_width()//2, 100))
    c = self.font_extra_small.render("Move: A/D   Jump: Space   Shoot: X   Knife: Z   Switch hero: T   Dash: tap a direction twice", True, (200,200,220)); self.screen.blit(c, (W//2 - c.get_width()//2, 130))
    mx, my = pygame.mouse.get_pos()
    for i, (label, key) in enumerate(PAUSE):
        r = pygame.Rect(250, 232 + i*40, 300, 34); on = r.collidepoint(mx, my)
        pygame.draw.rect(self.screen, (120,0,0) if on else (26,21,54), r, border_radius=6); pygame.draw.rect(self.screen, (57,230,208), r, 2, border_radius=6)
        t = self.font_small.render(f"{key}   {label}", True, (255,209,102) if on else (255,255,255)); self.screen.blit(t, t.get_rect(center=r.center))
    if getattr(self, "confirm_quit", False):
        r = pygame.Rect(180, 240, 440, 120); pygame.draw.rect(self.screen, (60,0,20), r, border_radius=10); pygame.draw.rect(self.screen, (255,255,255), r, 2, border_radius=10)
        t = self.font_small.render("Quit without saving?  Y = yes   N = no", True, (255,255,255)); self.screen.blit(t, t.get_rect(center=r.center))
    if self.pause_message:
        t = self.font_small.render(self.pause_message, True, (255,120,120)); self.screen.blit(t, (W//2 - t.get_width()//2, 540))
G.draw_pause = draw_pause

# wheel (slow motion) + team order + hooks
def make_companions(chapter, start_x):
    o = Config.companion_start_offsets; team = []
    for i, kind in enumerate(("luigi", "princess", "yoshi")):
        if chapter >= i + 1: team.append(game.Companion(start_x - o[i], 0, kind, o[i]))
    return team
G._make_companions = staticmethod(make_companions)
def cycle(self):
    if len(self.companions) < 1: self.eli = ("No friends yet. Beat the first boss!", 150); return
    self.wheel, self.wtick = True, 0; snd.play("switch")
def pick(self, kind):
    self.wheel = False; cur = self.mario.active_character
    if kind == cur: return
    for c in self.companions:
        if c.appearance == kind: c.appearance = cur; break
    self.mario.active_character = kind; self.eli = (f"NOW PLAYING: {WHO[kind].upper()}", 90)
G._cycle_character = cycle
base_events = G._events
def events(self):
    self.clicks = []
    for e in base_events(self):
        if e.type == pygame.MOUSEBUTTONDOWN: self.clicks.append(e.pos)
        yield e
G._events = events
base_keydown = G._handle_play_keydown
def keydown(self, key):
    if self.wheel:
        names = ["mario"] + [c.kind for c in self.companions]
        if pygame.K_1 <= key <= pygame.K_4 and key - pygame.K_1 < len(names): pick(self, names[key - pygame.K_1])
        elif key == pygame.K_t: self.wheel = False
        return
    if key in game.JUMP_KEYS: snd.play("jump")
    if key == pygame.K_z: snd.play("knife")
    return base_keydown(self, key)
G._handle_play_keydown = keydown
base_pause = G._pause
def _pause(self): self.wheel = False; self.confirm_quit = False; base_pause(self)
G._pause = _pause
base_up = G.update_play
def update(self):
    if self.wheel:
        self.wtick += 1; names = ["mario"] + [c.kind for c in self.companions]
        for pos in getattr(self, "clicks", []):
            for i, nme in enumerate(names):
                if pygame.Rect(150 + i*140, 250, 130, 90).collidepoint(pos): pick(self, nme)
        if self.wtick % 8: return
    if self.brief_n:
        n, self.brief_n = self.brief_n, None; ch = chapter_for_level(n); T = ttype(n)
        sc = [(5, f"MISSION {n}: {mission(n)}", lambda s, p, t: (city(s, ch, .15, p*120), gnd(s), hero(s, 100 + p*500, 380, 64, 1, t*8), [kid(s, 560 + i*34, 380, i, t*4 + i) for i in range(3)] if T != "boss" else person(s, 650, 380, 86, -1, 0, (13,13,20) if ch == 0 else (140,30,70), (0,0,0), face=ch != 0)))]
        tip = {"kill": "Take down his crew first, or someone left alive will shoot you.", "save": "Take every enemy down first, or the vehicle gets shot.", "escape": "Take everyone down for an easy escape.", "puzzle": "Reach the terminal at the end.", "boss": "Watch his attacks and keep shooting."}[T]
        start_film(self, sc, lambda: (setattr(self, "eli", (f"Nova, it is me, Eli. {mission(n)}. {tip}", 360)), snd.say(f"Nova, it is me, Eli. {mission(n)}. {tip}"))); return
    snd.music(chapter_for_level(self.current_level))
    if self.mario.hp <= 60 and not self.warned: self.warned = True; self.eli = ("Nova, you are hurt! Stay behind the roofs.", 200)
    if self.mario.hp > 120: self.warned = False
    base_up(self)
G.update_play = update
base_hurt = G._hurt
def hurt(self, a): snd.play("hurt"); return base_hurt(self, a)
G._hurt = hurt
base_kill = G._kill_enemy
def kill_enemy(self, e, c, shake=0): snd.play("die"); return base_kill(self, e, c, shake)
G._kill_enemy = kill_enemy
base_draw_play = G.draw_play
def draw_play(self):
    base_draw_play(self)
    if self.wheel:
        o = pygame.Surface((W, H)); o.set_alpha(120); o.fill((8,6,22)); self.screen.blit(o, (0, 0))
        t = self.font_medium.render("WHO DO YOU WANT TO BE?  (press 1-4 or click)", True, (255,255,255)); self.screen.blit(t, (W//2 - t.get_width()//2, 180))
        for i, k in enumerate(["mario"] + [c.kind for c in self.companions]):
            r = pygame.Rect(150 + i*140, 250, 130, 90); pygame.draw.rect(self.screen, (36,29,69), r, border_radius=8); pygame.draw.rect(self.screen, (57,230,208), r, 3, border_radius=8)
            t = self.font_small.render(f"{i+1}  {WHO[k]}", True, (255,255,255)); self.screen.blit(t, t.get_rect(center=r.center))
    if self.eli[1] > 0:
        self.eli = (self.eli[0], self.eli[1] - 1); r = pygame.Rect(20, 508, 760, 56); pygame.draw.rect(self.screen, (0,0,0), r, border_radius=8)
        for k, line in enumerate(wrap(self.font_extra_small, "ELI: " + self.eli[0], 730)[:2]): self.screen.blit(self.font_extra_small.render(line, True, (255,255,255)), (32, 516 + k*20))
    ch = chapter_for_level(self.current_level); me = WHO[self.mario.active_character]
    mates = ", ".join(WHO[k] for k in ["mario"] + [c.kind for c in self.companions] if k != self.mario.active_character) or "nobody yet"
    rect(self.screen, (57,230,208), 10, 126, 150, 20); self.screen.blit(self.font_extra_small.render("YOU: " + me, True, (8,6,22)), (16, 130))
    self.screen.blit(self.font_extra_small.render("FRIENDS: " + mates, True, (170,255,170)), (200, 130))
    self.screen.blit(self.font_extra_small.render("VS " + ", ".join(theme.SETS[ch]).upper(), True, (255,150,180)), (440, 130))
    self.screen.blit(self.font_extra_small.render("MISSION: " + mission(self.current_level)[:70], True, (255,255,255)), (10, 152))
G.draw_play = draw_play
base_load = G._load_level
def load_level(self, n, *a, **k):
    base_load(self, n, *a, **k)
    if n != self.last_brief: self.last_brief, self.brief_n = n, n
G._load_level = load_level
base_reset = G._reset_session
def reset(self): base_reset(self); self.last_brief, self.brief_n, self.wheel, self.warned, self.script, self.film, self.allies, self.clue = 0, None, False, False, None, None, [], ""
G._reset_session = reset
base_init = G.__init__
def init(self):
    self.eli, self.mini_wait, self.slot_mode, self.slot_idx, self.set_idx, self.settings_back, self.confirm_quit = ("", 0), 0, "new", 0, 0, "menu", False
    base_init(self); self._build_menu(); snd.music(0)
    if not getattr(game, "SKIP_INTRO", False): start_film(self, INTRO, lambda: setattr(self, "state", "menu"), say=True); self.state = "film"
G.__init__ = init
base_logic = G._logic_step
def logic(self):
    s = self.state
    if s == "film": film_step(self)
    elif s == "mini": mini_step(self)
    elif s == "slots": slots_step(self)
    elif s == "settings": settings_step(self)
    else: base_logic(self)
G._logic_step = logic
base_draw_state = G._draw_state
def draw_state(self):
    s = self.state
    if s == "film": film_draw(self)
    elif s == "mini": mini_draw(self)
    elif s == "slots": slots_draw(self)
    elif s == "settings": settings_draw(self)
    else: base_draw_state(self)
G._draw_state = draw_state
theme.human = lambda s, x, y, h, facing, frame, coat, hair, trim, skin=(232,179,143): person(s, x + 16, y + h, h, facing, frame*1.2 - .6, coat, hair, trim, skin)
