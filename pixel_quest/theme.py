"""Pixel Quest look, gun, knife, HP and the debug boss animation. Imported by main.py."""
import random, pygame
import game, player, companions, enemies, world_objects

HP_MAX = 200
ACCENTS = [(57,230,208),(255,209,102),(125,180,255),(255,138,61),(196,107,255)]
SKIES = [((27,20,70),(122,42,120)),((42,22,32),(196,96,47)),((2,3,15),(23,58,107)),((32,7,10),(156,42,30)),((10,0,22),(59,20,102))]

def box(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (int(x), int(y), int(w), int(h)))

def human(s, x, y, h, facing, frame, coat, hair, trim, skin=(232,179,143)):
    k, f, st = h/40, -1 if facing < 0 else 1, 3 if frame % 2 else -3
    def r(c, dx, dy, w, hh):
        box(s, c, x+16+(dx if f > 0 else -dx-w), y+h+dy*k, w, hh*k+1)
    r((43,51,88), -8+st, -13, 7, 11); r((57,67,110), 2-st, -13, 7, 11)
    r(trim, -9+st, -3, 10, 3); r(trim, 1-st, -3, 10, 3)
    r(coat, -10, -28, 20, 17); r(trim, -10, -16, 20, 2)
    r(skin, -6, -41, 14, 13); r(hair, -8, -43, 17, 6); r(hair, -8, -39, 4, 8)
    r((57,230,208), 2, -36, 8, 3)

LOOKS = {"luigi": (40,(31,165,140),(17,17,17),(232,246,255)),
         "princess": (48,(139,92,246),(207,214,230),(255,79,139)),
         "yoshi": (38,(255,214,10),(217,45,91),(57,230,208))}

def body(self, surface, x, y, clip_bottom=None):
    old = surface.get_clip()
    if clip_bottom is not None:
        surface.set_clip(pygame.Rect(0, 0, surface.get_width(), int(clip_bottom)))
    human(surface, x, y, self.rect.h, self.facing, getattr(self, "walk_frame", 0), (255,122,47), (36,26,48), (255,209,102))
    surface.set_clip(old)
player.Mario._draw_body = body

def luigi(s, x, y, facing=1, frame=0): h,c,hr,t = LOOKS["luigi"]; human(s,x,y,h,facing,frame,c,hr,t)
def yoshi(s, x, y, facing=1, frame=0): h,c,hr,t = LOOKS["yoshi"]; human(s,x,y,h,facing,frame,c,hr,t)
def princess(s, x, y, frame=0): h,c,hr,t = LOOKS["princess"]; human(s,x,y,h,1,frame,c,hr,t)
for m in (game, player, companions):
    for name, fn in (("draw_luigi",luigi),("draw_yoshi",yoshi),("draw_princess",princess)):
        if hasattr(m, name): setattr(m, name, fn)

def mush(self, screen, camera_x):
    x, y = self.rect.x-camera_x, self.rect.y
    if self.squish > 0:
        pygame.draw.ellipse(screen,(143,15,44),(x-4,y+27,44,9)); box(screen,(108,118,137),x+8,y+22,18,8); return
    human(screen,x,y,self.rect.h,1,pygame.time.get_ticks()//200,(108,118,137),(59,65,82),(57,230,208))
    box(screen,(32,36,47),x+9,y+4,16,9); box(screen,(255,51,85),x+12,y+6,11,3)
    box(screen,(0,0,0),x+1,y-8,30,4); box(screen,(255,51,85),x+1,y-8,30*getattr(self,"hp",100)/100,4)
enemies.Mushroom.draw = mush

def boss(self, screen, camera_x):
    if self.hurt > 0 and (self.hurt//3) % 2: return
    r = self.rect; x, y = r.x-camera_x, r.y
    cyber = self.variant != "normal"
    box(screen,(57,67,110),x+18,y+r.h-26,15,26); box(screen,(43,51,88),x+46,y+r.h-26,15,26)
    box(screen,(58,13,82) if cyber else (28,26,40),x+14,y+18,52,r.h-42)
    box(screen,(201,143,107),x+28,y,24,20); box(screen,(232,232,240),x+25,y-3,30,7); box(screen,(255,34,68),x+32,y+7,18,4)
    box(screen,(89,98,122),x-2,y+12,34,14); box(screen,(255,34,68),x+28,y+15,9,8)
enemies.Turtle.draw = boss

def pipe(self, screen, camera_x):
    x, y = self.world_x-camera_x, self.world_y
    box(screen,(47,54,84),x,y+18,52,62); box(screen,(23,26,43),x+8,y+28,36,44)
    for i in range(4): box(screen,(57,230,208),x+12,y+32+i*10,28,4)
    box(screen,(89,98,122),x-8,y,68,18); box(screen,(255,209,102),x-8,y,68,4)
world_objects.Pipe.draw = pipe

def kiosk(self, screen, camera_x):
    x, y = self.world_x-camera_x, self.world_y
    c = (57,230,208) if self.activated else (255,79,139)
    box(screen,(59,66,102),x-8,y+22,28,50); box(screen,c,x-4,y+28,20,18); box(screen,(89,98,122),x-12,y+16,36,6)
world_objects.Checkpoint.draw = kiosk

def car(self, screen, x, goal):
    y = goal.y+goal.h+20
    box(screen,(217,45,91),x-20,y-24,66,16); box(screen,(217,45,91),x-4,y-38,34,14); box(screen,(159,246,255),x+1,y-35,24,10)
    for dx in (-8,32): pygame.draw.circle(screen,(17,17,17),(int(x+dx),y-7),8)
game.Game._draw_goal_car = car

def background(chapter):
    old = game_bg(chapter); w, h = old.get_size(); s = pygame.Surface((w,h))
    a, b = SKIES[chapter]
    for y in range(h): box(s,[a[i]+(b[i]-a[i])*y/h for i in range(3)],0,y,w,1)
    rnd = random.Random(77+chapter)
    for col, step, lo, hi in (((36,29,69),110,180,360),((19,15,38),150,80,240)):
        for x in range(0,w,step):
            bh, bw = rnd.randint(lo,hi), rnd.randint(70,step-15); top = h-60-bh
            box(s,col,x,top,bw,h-top)
            for wy in range(top+12,h-80,22):
                for wx in range(x+10,x+bw-14,20):
                    if rnd.random() < .28: box(s,ACCENTS[chapter],wx,wy,8,5)
    return s
game_bg = game.make_bg_surface
game.make_bg_surface = background

for i, name in enumerate(["Neon Market","Crane Towers","Sky Orbit","Rust Furnace","Dead Network"]):
    game.chapters[i] = type(game.chapters[i])((name, *game.chapters[i][1:]))

G = game.Game
def hurt(self, amount):
    m = self.mario; m.hp = getattr(m,"hp",HP_MAX)-amount
    game.spawn_particles(m.rect.centerx,m.rect.centery,(196,22,58),count=10,spread=4)
    if m.hp <= 0:
        self._lose_life(); m.hp = HP_MAX
        return True
    m.invincibility_timer = game.Config.boss_hit_invincibility
    return False
G._hurt = hurt

def boss_hit(self, shake):
    self.mario.boss_hits += 1; self.camera.shake(shake)
    return self._hurt(-(-HP_MAX//game.Config.boss_hit_limit))
G._boss_hits_mario = boss_hit

base_respawn = G._respawn
def respawn(self, *a):
    base_respawn(self,*a); self.mario.hp = HP_MAX
G._respawn = respawn

base_keys = G._handle_play_keydown
def keys(self, key):
    if key == pygame.K_x:
        m = self.mario
        self.shots = getattr(self,"shots",[])
        if len(self.shots) < 4:
            kunai = game.chapter_for_level(self.current_level) in (1, 2)
            self.shots.append([pygame.Rect(m.rect.centerx+m.facing*18,m.rect.y+18,16 if kunai else 12,6 if kunai else 4),(16 if kunai else 13)*m.facing,40,self.level,50 if kunai else 30]); snd_play('kunai' if kunai else 'shoot')
    return base_keys(self,key)
G._handle_play_keydown = keys

base_update = G.update_play
def update(self):
    base_update(self)
    if self.state != "playing": return
    keep = []
    for shot in getattr(self,"shots",[]):
        r, vx, life, level, dmg = shot
        if level is not self.level or life <= 0: continue
        r.x += vx; shot[2] -= 1
        if r.collidelist([getattr(p,"rect",p) for p in self.solids]) >= 0: continue
        e = next((e for e in self.level[1] if e.alive and r.colliderect(e.rect)), None)
        if e:
            e.hp = getattr(e,"hp",100)-dmg
            game.spawn_particles(r.x,r.y,(196,22,58),count=8,spread=4)
            if e.hp <= 0: self._kill_enemy(e,(196,22,58))
            continue
        b = self.level[5]
        if b and b.alive and r.colliderect(b.rect):
            self._damage_boss(b)
            if dmg > 30 and b.alive: self._damage_boss(b)
            continue
        keep.append(shot)
    self.shots = keep
G.update_play = update

base_draw = G.draw_play
def draw(self):
    base_draw(self)
    cx = int(self.camera.x)+self.camera.shake_offset_x
    for r, vx, life, level, dmg in getattr(self,"shots",[]): box(self.screen,(255,224,102),r.x-cx,r.y,r.w,r.h)
    hp = max(0,getattr(self.mario,"hp",HP_MAX))
    box(self.screen,(0,0,0),88,44,154,20); box(self.screen,(57,230,208),90,46,hp*.75,16)
    self.screen.blit(self.font_extra_small.render(f"HP {hp}   LIVES {self.mario.lives}",True,(255,255,255)),(250,48))
G.draw_play = draw

base_next = G._next_level
def next_level(self):
    n = self.current_level
    if self.debug_active and n % 10 == 0:
        if n >= game.Config.max_levels:
            self.debug_active = False; self.state = "ending"; self.ending_stage = 1; self.end_timer = 0
            return
        self.debug_cs = n; self.cutscene_chapter = game.chapter_for_level(n+1)
        self.cutscene_timer = 0; self.state = "cutscene"
        return
    base_next(self)
G._next_level = next_level

base_cs = G.handle_cutscene
def cutscene(self):
    base_cs(self)
    n = getattr(self,"debug_cs",0)
    if n and self.state != "cutscene":
        self.debug_cs = 0; self._debug_return(f"LEVEL {n} CLEARED")
G.handle_cutscene = cutscene

# Jumping never kills, and there are no lucky blocks
G._is_stomp = lambda self, *a, **k: False
base_load = G._load_level
def load_level(self, *a, **k):
    base_load(self, *a, **k); self.level[4].clear(); self.mario.hp = HP_MAX
G._load_level = load_level

# ----- Rooftops, three enemy types per chapter, one boss attack set per chapter -----
def snd_play(n):
    import extras; extras.snd.play(n)
import level as level_mod
KINDS = {"punk":((255,122,47),"walk"),"ninja":((21,19,31),"dash"),"suit":((43,47,58),"gun"),"guard":((74,111,165),"walk"),
 "drone":((139,149,173),"fly"),"astro":((232,232,240),"gun"),"welder":((201,106,27),"walk"),"raider":((122,42,42),"dash"),
 "sniper":((75,90,50),"gun"),"clone":((90,45,145),"walk")}
SETS = [("punk","ninja","suit"),("suit","guard","ninja"),("drone","astro","ninja"),("welder","raider","sniper"),("clone","ninja","suit")]
MOVES = [("charge",),("missile",),("rain",),("wave",),("charge","missile","rain","wave")]
NAMES = ["THE COLLECTOR","VERA KADE","PILOT ZERO","FORGE","DIRECTOR CRANE"]
target = [None, []]   # the player, enemy shots

class Foe(enemies.Mushroom):
    def __init__(self, x, y, kind):
        super().__init__(x, y, 200); self.kind, self.cool, self.base_y = kind, 90, y
    def update(self, solids, terrain_solids=None):
        if self.squish > 0: self.squish -= 1; return
        ai, m = KINDS[self.kind][1], target[0]
        dx = m.rect.x-self.rect.x if m else 999
        near = abs(dx) < 330
        if ai == "fly":
            self.animation_timer += 1; t = self.animation_timer
            self.rect.x = self.start_x + 70*pygame.math.Vector2(1,0).rotate(t).y
            self.rect.y = self.base_y - 30 + 30*pygame.math.Vector2(1,0).rotate(t*3).y
        else:
            rush = ai == "dash" and abs(dx) < 240
            if rush or (ai == "gun" and near): self.direction = -1 if dx < 0 else 1
            self.speed = 0 if (ai == "gun" and near) else game.Config.enemy_speed*(3 if rush else 1)
            super().update(solids, terrain_solids)
        if ai in ("gun","fly") and near:
            self.cool -= 1
            if self.cool <= 0:
                self.cool = 110
                target[1].append([pygame.Rect(self.rect.x+16,self.rect.y+12,14,6), 5 if dx > 0 else -5, 0, 25])
    def draw(self, screen, camera_x):
        x, y, c = self.rect.x-camera_x, self.rect.y, KINDS[self.kind][0]
        if self.squish > 0:
            pygame.draw.ellipse(screen,(143,15,44),(x-4,y+27,44,9)); box(screen,c,x+6,y+21,20,8); return
        if self.kind == "drone":
            box(screen,c,x,y+8,34,14); box(screen,(255,51,85),x+12,y+13,10,5); box(screen,(57,230,208),x-8,y+3,50,3)
        else:
            human(screen,x,y-8,38,self.direction,pygame.time.get_ticks()//180,c,(21,19,31),(255,79,139))
            if self.kind == "ninja": box(screen,(21,19,31),x+9,y-7,17,9); box(screen,(232,232,240),x+13,y-4,10,2)
            if self.kind == "suit": box(screen,(255,255,255),x+14,y+6,6,8); box(screen,(217,45,91),x+16,y+7,2,8)
            if KINDS[self.kind][1] == "gun": box(screen,(207,214,230),x+(26 if self.direction>0 else -8),y+11,14,5)
        box(screen,(0,0,0),x+1,y-16,30,4); box(screen,(255,51,85),x+1,y-16,30*getattr(self,"hp",100)/100,4)

old_build = level_mod.build_level
def build(number, rng, player_x=50):
    built = old_build(number, rng, player_x)
    platforms, foes, pipes, checkpoints, blocks, boss, goal = built
    r = random.Random(500+number); gy = game.Config.ground_y; W = game.Config.level_width
    chapter = game.chapter_for_level(number)
    roofs = [pygame.Rect(-200,gy,720,100)]; new = []; x = 520; i = 0; saved = None
    end = W-(1500 if number % 10 == 0 else 420)
    while x < end:
        x += r.randint(80, max(80,min(140,90+number)))
        mid = saved is None and x > W//2
        w, y = (420, gy) if mid else (r.randint(230,420), gy-r.choice((0,30,60)))
        if x+w > end: break
        roofs.append(pygame.Rect(x,y,w,gy+100-y))
        if mid: saved = x+60
        else: new.append(Foe(x+w-110,y-30,SETS[chapter][i % 3])); i += 1
        x += w
    roofs.append(pygame.Rect(x+100,gy,W-x-100,100))
    checkpoints[:] = [world_objects.Checkpoint(saved or 260, gy)]
    platforms[:] = roofs; foes[:] = new; pipes.clear(); blocks.clear()
    return built
level_mod.build_level = game.build_level = build

old_load = G._load_level
def load2(self, *a, **k):
    old_load(self,*a,**k); target[0] = self.mario; target[1].clear(); self.boss_cool = 120; self.boss_turn = 0
G._load_level = load2

old_update = G.update_play
def update2(self):
    target[0] = self.mario
    old_update(self)
    if self.state != "playing": return
    m, b, shots, gy = self.mario, self.level[5], target[1], game.Config.ground_y
    if b and b.alive and abs(b.rect.x-m.rect.x) < 700:
        self.boss_cool -= 1
        if self.boss_cool <= 0:
            chapter = game.chapter_for_level(self.current_level)
            kind = MOVES[chapter][self.boss_turn % len(MOVES[chapter])]; self.boss_turn += 1; self.boss_cool = 100
            d = -1 if m.rect.x < b.rect.x else 1; bx = b.rect.centerx
            def add(x,y,w,h,vx,vy,dmg): shots.append([pygame.Rect(x,y,w,h),vx,vy,dmg])
            if kind == "missile": add(bx, gy-(24 if self.boss_turn % 2 else 70),32,12,7*d,0,40)
            if kind == "wave":
                for gap in (0,210): add(bx-d*gap,gy-22,22,22,6*d,0,35)
            if kind == "rain":
                for o in (-130,0,130): add(m.rect.x+o,-40,12,30,0,7,40)
            if kind == "charge":
                for o in (0,28): add(bx,gy-30-o,18,8,9*d,0,30)
    for shot in shots[:]:
        rect, vx, vy, dmg = shot; rect.x += vx; rect.y += vy
        if m.invincibility_timer == 0 and rect.colliderect(m.rect):
            shots.remove(shot); self._hurt(dmg)
        elif rect.y > 600 or abs(rect.x-m.rect.x) > 900:
            shots.remove(shot)
G.update_play = update2

old_draw = G.draw_play
def draw2(self):
    old_draw(self)
    cx = int(self.camera.x)+self.camera.shake_offset_x
    for rect, vx, vy, dmg in target[1]: box(self.screen,(255,183,3) if rect.w > 20 else (255,51,85),rect.x-cx,rect.y,rect.w,rect.h)
    b = self.level[5]
    if b and b.alive:
        self.screen.blit(self.font_extra_small.render(NAMES[game.chapter_for_level(self.current_level)],True,(255,79,139)),(b.rect.x-cx,b.rect.y-24))
G.draw_play = draw2

# feet of the third companion rest on the roof
companions.PRINCESS_SINK = 10

import extras  # missions, films, sound, save slots, pause menu
