import pygame, sys, math, random

WIDTH, HEIGHT       = 450, 450
FPS                 = 60
HIT_COOLDOWN_MS     = 500     # iframes
WEAPON_BASE_WIDTH   = 8
WEAPON_BASE_LENGTH  = 40
SWORD_BASE_DAMAGE   = 1 
MAX_HEALTH          = 100

def ccw(ax, ay, bx, by, cx, cy):
    return (cy - ay)*(bx - ax) > (by - ay)*(cx - ax)

def segments_intersect(p1, p2, q1, q2):
    return (ccw(p1[0],p1[1], q1[0],q1[1], q2[0],q2[1]) !=
            ccw(p2[0],p2[1], q1[0],q1[1], q2[0],q2[1]) and
            ccw(p1[0],p1[1], p2[0],p2[1], q1[0],q1[1]) !=
            ccw(p1[0],p1[1], p2[0],p2[1], q2[0],q2[1]))

class Ball:
    def __init__(self, x, y, r, color, weapon_type):
        self.x, self.y      = x, y
        self.r              = r
        self.color          = color
        self.vx, self.vy    = random.uniform(-3,3), random.uniform(-3,3)
        self.hp             = MAX_HEALTH
        self.alive          = True
        self.last_hit_time  = 0
        self.weapon         = Weapon(self, weapon_type)

    def move(self):
        if not self.alive: return
        self.x += self.vx
        self.y += self.vy

        # bounce off walls
        if self.x - self.r < 0:
            self.x, self.vx = self.r, -self.vx
        elif self.x + self.r > WIDTH:
            self.x, self.vx = WIDTH - self.r, -self.vx
        if self.y - self.r < 0:
            self.y, self.vy = self.r, -self.vy
        elif self.y + self.r > HEIGHT:
            self.y, self.vy = HEIGHT - self.r, -self.vy

        self.weapon.update()

    def draw(self, surf, font, y_offset):
        if not self.alive: return
        pygame.draw.circle(surf, self.color, (int(self.x),int(self.y)), self.r)
        bar_w = self.r*2
        hp_ratio = max(self.hp,0)/MAX_HEALTH
        pygame.draw.rect(surf, (50,50,50),
                         (self.x-self.r, self.y-self.r-12, bar_w, 6))
        pygame.draw.rect(surf, (200,50,50),
                         (self.x-self.r, self.y-self.r-12, bar_w*hp_ratio, 6))
        self.weapon.draw(surf)
        if self.weapon.type=='sword':
            d = f"{self.weapon.damage:.1f}"
            surf.blit(font.render(f"Sword HP: {self.hp}", True, (255,255,255)), (10, y_offset))
            surf.blit(font.render(f"Sword dmg/strike: {d}", True, (255,255,255)), (10, y_offset+20))
        else:
            d = f"{self.weapon.damage:.1f}"
            L = f"{self.weapon.length:.1f}"
            surf.blit(font.render(f"Spear HP: {self.hp}", True, (255,255,255)), (10, y_offset))
            surf.blit(font.render(f"Spear dmg/strike: {d}", True, (255,255,255)), (10, y_offset+20))
            surf.blit(font.render(f"Spear length: {L}", True, (255,255,255)), (10, y_offset+40))

class Weapon:
    def __init__(self, parent, wtype):
        self.parent  = parent
        self.type    = wtype
        self.angle   = random.uniform(0, math.pi*2)
        self.ang_vel = random.choice([1,-1]) * 0.08
        self.width   = WEAPON_BASE_WIDTH
        self.length  = WEAPON_BASE_LENGTH
        self.damage  = SWORD_BASE_DAMAGE

    def update(self):
        self.angle += self.ang_vel

    def draw(self, surf):
        if not self.parent.alive: return
        cx, cy = self.parent.x, self.parent.y
        ex = cx + math.cos(self.angle)*self.length
        ey = cy + math.sin(self.angle)*self.length
        color = (255,220,50) if self.type=='sword' else (50,200,220)
        pygame.draw.line(surf, color, (cx,cy), (ex,ey), self.width)

    def check_hit(self, other):
        if not other.alive: return False
        cx, cy = self.parent.x, self.parent.y
        ex, ey = cx + math.cos(self.angle)*self.length, cy + math.sin(self.angle)*self.length
        dx, dy = ex-cx, ey-cy
        t = ((other.x-cx)*dx + (other.y-cy)*dy) / (dx*dx+dy*dy)
        t = max(0, min(1, t))
        px, py = cx + t*dx, cy + t*dy
        return math.hypot(px-other.x, py-other.y) < other.r

pygame.init()
screen   = pygame.display.set_mode((WIDTH, HEIGHT))
clock    = pygame.time.Clock()
font     = pygame.font.SysFont(None, 24)
win_font = pygame.font.SysFont(None, 72)

ball1 = Ball(WIDTH*0.3, HEIGHT*0.5, 25, (200,50,50), 'sword')
ball2 = Ball(WIDTH*0.7, HEIGHT*0.5, 25, (50,50,200),  'spear')

last_weapon_hit_time = 0
game_over = False
winner    = None

while True:
    now = pygame.time.get_ticks()
    for evt in pygame.event.get():
        if evt.type == pygame.QUIT:
            pygame.quit(); sys.exit()

    if game_over:
        screen.fill((30,30,30))
        msg = f"{winner.capitalize()} Wins!"
        txt = win_font.render(msg, True, (255,255,255))
        rect = txt.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(txt, rect)
        pygame.display.flip()
        clock.tick(FPS)
        continue

    ball1.move(); ball2.move()

    for attacker, defender in ((ball1,ball2),(ball2,ball1)):
        if now - defender.last_hit_time > HIT_COOLDOWN_MS and attacker.weapon.check_hit(defender):
            defender.last_hit_time = now
            attacker.weapon.ang_vel *= -1
            attacker.vx, defender.vx = -attacker.vx, -defender.vx
            attacker.vy, defender.vy = -attacker.vy, -defender.vy
            dmg = attacker.weapon.damage
            defender.hp -= dmg
            if attacker.weapon.type=='spear':
                attacker.weapon.length += 4
                attacker.weapon.damage += 0.5
            else:
                attacker.weapon.damage += 1
            if defender.hp <= 0:
                game_over = True
                winner = attacker.weapon.type

    c1 = (ball1.x, ball1.y)
    e1 = (ball1.x + math.cos(ball1.weapon.angle)*ball1.weapon.length,
          ball1.y + math.sin(ball1.weapon.angle)*ball1.weapon.length)
    c2 = (ball2.x, ball2.y)
    e2 = (ball2.x + math.cos(ball2.weapon.angle)*ball2.weapon.length,
          ball2.y + math.sin(ball2.weapon.angle)*ball2.weapon.length)
    if now - last_weapon_hit_time > HIT_COOLDOWN_MS and segments_intersect(c1,e1,c2,e2):
        last_weapon_hit_time = now
        ball1.weapon.ang_vel *= -1
        ball2.weapon.ang_vel *= -1
        ball1.vx, ball1.vy = -ball1.vx, -ball1.vy
        ball2.vx, ball2.vy = -ball2.vx, -ball2.vy

    # collision logic, preventing clipping)
    dx, dy = ball2.x - ball1.x, ball2.y - ball1.y
    dist   = math.hypot(dx, dy)
    min_d  = ball1.r + ball2.r
    if dist < min_d and dist != 0:
        overlap = min_d - dist
        nx, ny  = dx/dist, dy/dist
        ball1.x -= nx*overlap/2; ball1.y -= ny*overlap/2
        ball2.x += nx*overlap/2; ball2.y += ny*overlap/2
        # exchange momentum
        rvx = ball1.vx - ball2.vx
        rvy = ball1.vy - ball2.vy
        vn  = rvx*nx + rvy*ny
        if vn < 0:
            j = -vn
            ball1.vx += j*nx; ball1.vy += j*ny
            ball2.vx -= j*nx; ball2.vy -= j*ny
    
    # Periodic dash aggression every 3s
    if now % 3000 < clock.get_time():
        dx, dy = ball2.x - ball1.x, ball2.y - ball1.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            nx, ny = dx/dist, dy/dist
            ball1.vx += 1.2 * nx
            ball1.vy += 1.2 * ny
            ball2.vx -= 1.2 * nx
            ball2.vy -= 1.2 * ny

    # ball1 chases ball2 if >100px apart
    dx, dy = ball2.x - ball1.x, ball2.y - ball1.y
    dist = math.hypot(dx, dy)
    if dist > 100:
        nx, ny = dx/dist, dy/dist
        ball1.vx += 0.2 * nx
        ball1.vy += 0.2 * ny

    screen.fill((30,30,30))
    ball1.draw(screen, font, y_offset=10)
    ball2.draw(screen, font, y_offset=60)
    pygame.display.flip()
    clock.tick(FPS)
