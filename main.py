import pygame
import random
import sys

# Initialize pygame and font
pygame.init()
pygame.font.init()
font = pygame.font.SysFont('Arial', 16)
bold_font = pygame.font.SysFont('Arial', 18, bold=True)
large_font = pygame.font.SysFont('Arial', 24, bold=True)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (80, 80, 80)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 50)
DARK_GREEN = (34, 139, 34)
PANEL_COLOR = (20, 20, 30)
SCANNER_COLOR = (0, 255, 255, 60) # Transparent cyan for AI vision

# Screen setup
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Smart Traffic Light Optimization Simulation")
clock = pygame.time.Clock()

# Traffic Light States
state = 0
timer = 0
YELLOW_TIME = 60

# Smart Feature Variables
ns_queue = 0
ew_queue = 0
ns_green_time = 120 
ew_green_time = 120 

class Car:
    def __init__(self, direction):
        self.direction = direction
        self.speed = 3.0 + random.uniform(-0.5, 0.5) 
        self.width = 30
        self.height = 30
        self.color = random.choice([(255,50,50), (50,150,255), (50,255,255), (255,50,255), (255,165,50), (220,220,220)])
        self.stopped = False
        
        # Directions: 0=Right(W->E), 1=Left(E->W), 2=Down(N->S), 3=Up(S->N)
        if direction == 0:
            self.x = -self.width
            self.y = 410
        elif direction == 1:
            self.x = WIDTH
            self.y = 360
        elif direction == 2:
            self.x = 360
            self.y = -self.height
        elif direction == 3:
            self.x = 410
            self.y = HEIGHT

    def move(self):
        if not self.stopped:
            if self.direction == 0: self.x += self.speed
            elif self.direction == 1: self.x -= self.speed
            elif self.direction == 2: self.y += self.speed
            elif self.direction == 3: self.y -= self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=6)
        # Draw a little windshield to show direction
        if self.direction == 0: pygame.draw.rect(surface, BLACK, (self.x+20, self.y+5, 10, 20))
        if self.direction == 1: pygame.draw.rect(surface, BLACK, (self.x, self.y+5, 10, 20))
        if self.direction == 2: pygame.draw.rect(surface, BLACK, (self.x+5, self.y+20, 20, 10))
        if self.direction == 3: pygame.draw.rect(surface, BLACK, (self.x+5, self.y, 20, 10))

cars = []

def update_traffic_lights():
    global state, timer, ns_green_time, ew_green_time, ns_queue, ew_queue
    timer += 1
    
    # 1. REAL-TIME AI SCANNING: Count exactly how many cars are stopped waiting right now.
    ns_queue = sum(1 for c in cars if c.stopped and c.direction in [2, 3])
    ew_queue = sum(1 for c in cars if c.stopped and c.direction in [0, 1])

    # 2. THE SMART LOGIC: Give exactly enough time to clear the queue (plus a small base time).
    # If there are 10 cars, it stays green for a long time. If 0 cars, it turns red quickly!
    ns_green_time = max(60, 60 + (ns_queue * 40)) 
    ew_green_time = max(60, 60 + (ew_queue * 40))

    current_green_limit = ns_green_time if state == 0 else ew_green_time

    # 3. FAST-TRACKING: If one road is completely empty but the other has cars, instantly switch!
    if state == 0 and ew_queue > 0 and ns_queue == 0 and timer > 60:
        timer = current_green_limit # Force light to change to yellow immediately
    if state == 2 and ns_queue > 0 and ew_queue == 0 and timer > 60:
        timer = current_green_limit # Force light to change to yellow immediately

    # Cycle the lights
    if state == 0 and timer >= current_green_limit:
        state = 1
        timer = 0
    elif state == 1 and timer >= YELLOW_TIME:
        state = 2
        timer = 0
    elif state == 2 and timer >= current_green_limit:
        state = 3
        timer = 0
    elif state == 3 and timer >= YELLOW_TIME:
        state = 0
        timer = 0

def check_stop(car):
    car.stopped = False
    
    if car.direction == 2: 
        if state in [2, 3] and 310 < car.y + car.height < 350: car.stopped = True
    elif car.direction == 3:
        if state in [2, 3] and 450 < car.y < 490: car.stopped = True
    elif car.direction == 0:
        if state in [0, 1] and 310 < car.x + car.width < 350: car.stopped = True
    elif car.direction == 1:
        if state in [0, 1] and 450 < car.x < 490: car.stopped = True
            
    # Keep distance from car in front
    for other in cars:
        if other != car and other.direction == car.direction:
            if car.direction == 0 and 0 < other.x - (car.x + car.width) < 15: car.stopped = True
            if car.direction == 1 and 0 < car.x - (other.x + other.width) < 15: car.stopped = True
            if car.direction == 2 and 0 < other.y - (car.y + car.height) < 15: car.stopped = True
            if car.direction == 3 and 0 < car.y - (other.y + other.height) < 15: car.stopped = True

def draw_environment():
    screen.fill(DARK_GREEN)
    
    # Draw Roads
    pygame.draw.rect(screen, GRAY, (0, 350, 800, 100)) # East-West
    pygame.draw.rect(screen, GRAY, (350, 0, 100, 800)) # North-South
    for i in range(0, 800, 40):
        if not (350 <= i <= 450):
            pygame.draw.rect(screen, WHITE, (i, 398, 20, 4))
            pygame.draw.rect(screen, WHITE, (398, i, 4, 20))
            
    # Draw AI Camera Vision Zones (Transparent Blue boxes)
    overlay = pygame.Surface((800, 800), pygame.SRCALPHA)
    pygame.draw.rect(overlay, SCANNER_COLOR, (350, 0, 100, 340))   # North Scanner
    pygame.draw.rect(overlay, SCANNER_COLOR, (350, 460, 100, 340)) # South Scanner
    pygame.draw.rect(overlay, SCANNER_COLOR, (0, 350, 340, 100))   # West Scanner
    pygame.draw.rect(overlay, SCANNER_COLOR, (460, 350, 340, 100)) # East Scanner
    screen.blit(overlay, (0,0))
    
    # Draw Traffic Lights
    ns_color = GREEN if state == 0 else YELLOW if state == 1 else RED
    pygame.draw.circle(screen, ns_color, (330, 330), 12)
    pygame.draw.circle(screen, ns_color, (470, 470), 12)
    
    ew_color = GREEN if state == 2 else YELLOW if state == 3 else RED
    pygame.draw.circle(screen, ew_color, (330, 470), 12)
    pygame.draw.circle(screen, ew_color, (470, 330), 12)
    
    # Display Live AI Camera Detection Text right on the roads
    ns_detect = bold_font.render(f"[AI Scanner] N/S Queue: {ns_queue}", True, (0, 255, 255))
    ew_detect = bold_font.render(f"[AI Scanner] E/W Queue: {ew_queue}", True, (0, 255, 255))
    screen.blit(ns_detect, (355, 300))
    screen.blit(ew_detect, (150, 355))

def draw_dashboard():
    pygame.draw.rect(screen, PANEL_COLOR, (10, 10, 350, 220), border_radius=10)
    pygame.draw.rect(screen, (0, 255, 255), (10, 10, 350, 220), width=3, border_radius=10) # Cyan glowing border
    
    title = large_font.render("AI Traffic Neural Controller", True, YELLOW)
    screen.blit(title, (20, 20))
    
    status_txt = font.render(f"Real-Time Smart Mode: ACTIVE", True, GREEN)
    screen.blit(status_txt, (20, 60))
    
    ns_status = "GREEN" if state == 0 else "YELLOW" if state == 1 else "RED"
    ew_status = "GREEN" if state == 2 else "YELLOW" if state == 3 else "RED"
    
    current_limit = ns_green_time if state == 0 else ew_green_time if state == 2 else YELLOW_TIME
    time_left = max(0, (current_limit - timer) // 60)
    
    ns_txt = font.render(f"North/South Light: {ns_status}", True, WHITE)
    ew_txt = font.render(f"East/West Light: {ew_status}", True, WHITE)
    timer_txt = bold_font.render(f"Allocated Time Remaining: {time_left}s", True, (0, 255, 255))
    
    screen.blit(ns_txt, (20, 90))
    screen.blit(ew_txt, (20, 110))
    screen.blit(timer_txt, (20, 140))
    
    # Interactive Instruction for the Examiner
    instruct_title = bold_font.render("DEMO: Press SPACEBAR", True, RED)
    instruct_desc = font.render("To trigger a massive Rush Hour traffic jam", True, WHITE)
    screen.blit(instruct_title, (20, 180))
    screen.blit(instruct_desc, (20, 200))

# Main Game Loop
running = True
spawn_timer = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # Trigger a massive traffic jam on the North -> South road to demo the AI
                for i in range(12):
                    c = Car(2)
                    c.y = - (i * 40) # Stack them up offscreen waiting to come down
                    cars.append(c)
            
    update_traffic_lights()
    
    spawn_timer += 1
    if spawn_timer > random.randint(30, 80): 
        cars.append(Car(random.randint(0, 3)))
        spawn_timer = 0
        
    draw_environment()
    draw_dashboard()
    
    for car in cars:
        check_stop(car)
        car.move()
        car.draw(screen)
        
    cars = [c for c in cars if -100 < c.x < WIDTH+100 and -100 < c.y < HEIGHT+100]
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
