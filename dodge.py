import pygame #tkinter, kivy
import random
import math
import sys
import os

pygame.init()

WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("go dodge")

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 50)
PURPLE = (180, 70, 200)
ORANGE = (255, 150, 50)
CYAN = (50, 200, 255)

class Player:
    def __init__(self):
        self.size = 20
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.speed = 5
        self.lives = 3
        self.immortal = False
        self.immortal_timer = 0
        self.speed_boost = False
        self.speed_boost_timer = 0
        self.color = BLUE
    
    def move(self, keys):
        current_speed = self.speed * 1.5 if self.speed_boost else self.speed
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x = max(self.size // 2, self.x - current_speed)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x = min(WIDTH - self.size // 2, self.x + current_speed)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y = max(self.size // 2, self.y - current_speed)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y = min(HEIGHT - self.size // 2, self.y + current_speed)
    
    def draw(self):
        if self.immortal and pygame.time.get_ticks() % 300 < 150:
            color = WHITE
        else:
            color = self.color
            
        pygame.draw.rect(screen, color, (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
    
    def update_timers(self):
        current_time = pygame.time.get_ticks()
        
        if self.immortal and current_time - self.immortal_timer > 3000:
            self.immortal = False
            
        if self.speed_boost and current_time - self.speed_boost_timer > 5000:
            self.speed_boost = False
            self.color = BLUE

class Bullet:
    def __init__(self, speed_multiplier, x=None, y=None, target_x=None, target_y=None, homing=False):
        self.size = random.randint(5, 15)
        
        if x is not None and y is not None:
            self.x = x
            self.y = y
        else:
            side = random.randint(0, 3)
            if side == 0:
                self.x = random.randint(0, WIDTH)
                self.y = -self.size
            elif side == 1:
                self.x = WIDTH + self.size
                self.y = random.randint(0, HEIGHT)
            elif side == 2:
                self.x = random.randint(0, WIDTH)
                self.y = HEIGHT + self.size
            else:
                self.x = -self.size
                self.y = random.randint(0, HEIGHT)
        
        if target_x is not None and target_y is not None:
            angle = math.atan2(target_y - self.y, target_x - self.x)
        else:
            center_x, center_y = WIDTH // 2, HEIGHT // 2
            random_offset = random.uniform(-0.5, 0.5)
            angle = math.atan2(center_y - self.y, center_x - self.x) + random_offset
        
        speed = random.uniform(2, 4) * speed_multiplier
        
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        
        self.homing = homing
        self.homing_strength = 0.05 if homing else 0
        
        self.color = (random.randint(150, 255), random.randint(50, 150), random.randint(50, 150))
    
    def move(self, target_x=None, target_y=None):
        if self.homing and target_x is not None and target_y is not None:
            angle = math.atan2(target_y - self.y, target_x - self.x)
            current_angle = math.atan2(self.dy, self.dx)
            
            new_angle = current_angle + (angle - current_angle) * self.homing_strength
            
            speed = math.sqrt(self.dx**2 + self.dy**2)
            self.dx = math.cos(new_angle) * speed
            self.dy = math.sin(new_angle) * speed
        
        self.x += self.dx
        self.y += self.dy
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
    
    def is_off_screen(self):
        return (self.x < -self.size or self.x > WIDTH + self.size or 
                self.y < -self.size or self.y > HEIGHT + self.size)

class PowerUp:
    def __init__(self):
        self.size = 15
        self.x = random.randint(self.size, WIDTH - self.size)
        self.y = random.randint(self.size, HEIGHT - self.size)
        self.type = random.choice(["immortality", "speed", "life"])
        
        if self.type == "immortality":
            self.color = YELLOW
        elif self.type == "speed":
            self.color = GREEN
        else:
            self.color = RED
    
    def draw(self):
        draw_x = max(self.size, min(self.x, WIDTH - self.size))
        draw_y = max(self.size, min(self.y, HEIGHT - self.size))
        pygame.draw.circle(screen, self.color, (draw_x, draw_y), self.size)
        
        if self.type == "immortality":
            pygame.draw.circle(screen, BLACK, (draw_x, draw_y), self.size // 2, 2)
        elif self.type == "speed":
            pygame.draw.polygon(screen, BLACK, [
                (draw_x - self.size//2, draw_y - self.size//3),
                (draw_x + self.size//2, draw_y),
                (draw_x - self.size//2, draw_y + self.size//3)
            ])
        else:
            pygame.draw.rect(screen, BLACK, (draw_x - self.size//3, draw_y - self.size//3, 
                                            self.size*2//3, self.size*2//3))

class BlockEnemy:
    def __init__(self, target_x, target_y, speed_multiplier=1.0):
        self.size = random.randint(40, 80)
        side = random.randint(0, 3)
        if side == 0:
            self.x = random.randint(0, WIDTH)
            self.y = -self.size
        elif side == 1:
            self.x = WIDTH + self.size
            self.y = random.randint(0, HEIGHT)
        elif side == 2:
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + self.size
        else:
            self.x = -self.size
            self.y = random.randint(0, HEIGHT)
        
        target_offset_x = random.uniform(-100, 100)
        target_offset_y = random.uniform(-100, 100)
        
        angle = math.atan2(target_y + target_offset_y - self.y, target_x + target_offset_x - self.x)
        speed = random.uniform(0.6, 1.4) * speed_multiplier
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        self.color = PURPLE
    
    def move(self):
        self.x += self.dx
        self.y += self.dy
    
    def draw(self):
        pygame.draw.rect(screen, self.color, (int(self.x - self.size/2), int(self.y - self.size/2), self.size, self.size))
    
    def is_off_screen(self):
        return (self.x < -self.size*2 or self.x > WIDTH + self.size*2 or 
                self.y < -self.size*2 or self.y > HEIGHT + self.size*2)

class LineEnemy:
    def __init__(self, speed_multiplier=1.0):
        self.length = random.randint(180, 300)
        self.thickness = random.randint(5, 12)
        
        direction_type = random.choice(['horizontal', 'vertical', 'diagonal'])
        
        if direction_type == 'horizontal':
            if random.choice([True, False]):
                x1 = -self.length
                x2 = 0
                direction = 1
            else:
                x1 = WIDTH + self.length
                x2 = WIDTH
                direction = -1
            y = random.randint(self.thickness, HEIGHT - self.thickness)
            self.x1, self.y1 = x1, y
            self.x2, self.y2 = x2, y
            base_speed = random.uniform(5.0, 7.0)
            self.dx = base_speed * direction * speed_multiplier
            self.dy = 0
            
        elif direction_type == 'vertical':
            if random.choice([True, False]):
                y1 = -self.length
                y2 = 0
                direction = 1
            else:
                y1 = HEIGHT + self.length
                y2 = HEIGHT
                direction = -1
            x = random.randint(self.thickness, WIDTH - self.thickness)
            self.x1, self.y1 = x, y1
            self.x2, self.y2 = x, y2
            base_speed = random.uniform(5.0, 7.0)
            self.dx = 0
            self.dy = base_speed * direction * speed_multiplier
            
        else:
            corner = random.randint(0, 3)
            if corner == 0:
                self.x1, self.y1 = -self.length, -self.length
                self.x2, self.y2 = 0, 0
                self.dx = random.uniform(5.0, 7.0) * speed_multiplier
                self.dy = random.uniform(5.0, 7.0) * speed_multiplier
            elif corner == 1:
                self.x1, self.y1 = WIDTH + self.length, -self.length
                self.x2, self.y2 = WIDTH, 0
                self.dx = -random.uniform(5.0, 7.0) * speed_multiplier
                self.dy = random.uniform(5.0, 7.0) * speed_multiplier
            elif corner == 2:
                self.x1, self.y1 = WIDTH + self.length, HEIGHT + self.length
                self.x2, self.y2 = WIDTH, HEIGHT
                self.dx = -random.uniform(5.0, 7.0) * speed_multiplier
                self.dy = -random.uniform(5.0, 7.0) * speed_multiplier
            else:
                self.x1, self.y1 = -self.length, HEIGHT + self.length
                self.x2, self.y2 = 0, HEIGHT
                self.dx = random.uniform(5.0, 7.0) * speed_multiplier
                self.dy = -random.uniform(5.0, 7.0) * speed_multiplier
        
        self.color = (200, 120, 20)
    
    def move(self):
        self.x1 += self.dx; self.x2 += self.dx
        self.y1 += self.dy; self.y2 += self.dy
    
    def draw(self):
        pygame.draw.line(screen, self.color, (int(self.x1), int(self.y1)), (int(self.x2), int(self.y2)), self.thickness)
    
    def is_off_screen(self):
        off1 = (self.x1 < -self.length or self.x1 > WIDTH + self.length or self.y1 < -self.length or self.y1 > HEIGHT + self.length)
        off2 = (self.x2 < -self.length or self.x2 > WIDTH + self.length or self.y2 < -self.length or self.y2 > HEIGHT + self.length)
        return off1 and off2
    
    def point_distance_to_segment(self, px, py):
        vx = self.x2 - self.x1
        vy = self.y2 - self.y1
        wx = px - self.x1
        wy = py - self.y1
        c1 = vx*wx + vy*wy
        if c1 <= 0:
            return math.hypot(px - self.x1, py - self.y1)
        c2 = vx*vx + vy*vy
        if c2 <= c1:
            return math.hypot(px - self.x2, py - self.y2)
        b = c1 / c2
        projx = self.x1 + b * vx
        projy = self.y1 + b * vy
        return math.hypot(px - projx, py - projy)

class CornerShooter:
    def __init__(self, player_x, player_y):
        self.size = 30
        self.corner = random.randint(0, 3)
        if self.corner == 0:
            self.x = self.size
            self.y = self.size
        elif self.corner == 1:
            self.x = WIDTH - self.size
            self.y = self.size
        elif self.corner == 2:
            self.x = WIDTH - self.size
            self.y = HEIGHT - self.size
        else:
            self.x = self.size
            self.y = HEIGHT - self.size
            
        self.shoot_timer = 0
        self.shoot_interval = 250
        self.color = ORANGE
        self.bullets = []
    
    def update(self, player_x, player_y, speed_multiplier):
        current_time = pygame.time.get_ticks()
        
        if current_time - self.shoot_timer > self.shoot_interval:
            bullet = Bullet(
                speed_multiplier * 1.5, 
                x=self.x, 
                y=self.y, 
                target_x=player_x, 
                target_y=player_y,
                homing=True
            )
            bullet.color = CYAN
            self.bullets.append(bullet)
            self.shoot_timer = current_time
        
        for bullet in self.bullets[:]:
            bullet.move(player_x, player_y)
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
    
    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
        
        for bullet in self.bullets:
            bullet.draw()
    
    def check_collisions(self, player_x, player_y, player_size, player_immortal):
        for bullet in self.bullets[:]:
            distance = math.hypot(player_x - bullet.x, player_y - bullet.y)
            if distance < (player_size // 2 + bullet.size) and not player_immortal:
                self.bullets.remove(bullet)
                return True
        return False

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.font = pygame.font.SysFont(None, 36)
    
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)
        
        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered
    
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class Game:
    def __init__(self):
        self.player = Player()
        self.bullets = []
        self.powerups = []
        self.blocks = []
        self.lines = []
        self.corner_shooters = []
        self.score = 0
        self.high_score = self.load_high_score()
        self.bullet_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.block_spawn_timer = 0
        self.line_spawn_timer = 0
        self.speed_multiplier = 1.0
        self.game_over = False
        self.started = False
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        
        button_width, button_height = 200, 60
        self.start_button = Button(
            WIDTH//2 - button_width//2, 
            HEIGHT//2 - button_height//2, 
            button_width, 
            button_height, 
            "START GAME", 
            GREEN, 
            (100, 255, 100)
        )
    
    def load_high_score(self):
        try:
            if os.path.exists("highscore.txt"):
                with open("highscore.txt", "r") as file:
                    return int(file.read())
        except:
            pass
        return 0
    
    def save_high_score(self):
        try:
            with open("highscore.txt", "w") as file:
                file.write(str(self.high_score))
        except:
            pass
    
    def spawn_bullet(self):
        if not self.started:
            return
        
        current_time = pygame.time.get_ticks()
        spawn_interval = random.randint(300, 700)
        if current_time - self.bullet_spawn_timer > spawn_interval:
            self.bullets.append(Bullet(self.speed_multiplier))
            self.bullet_spawn_timer = current_time

            if len(self.bullets) % 10 == 0:
                self.speed_multiplier += 0.1
    
    def spawn_powerup(self):
        if not self.started:
            return
        
        current_time = pygame.time.get_ticks()
        spawn_interval = random.randint(8000, 15000)
        if current_time - self.powerup_spawn_timer > spawn_interval:
            self.powerups.append(PowerUp())
            self.powerup_spawn_timer = current_time

    def spawn_block(self):
        if not self.started:
            return
        
        current_time = pygame.time.get_ticks()
        spawn_interval = random.randint(5000, 12000)
        if current_time - self.block_spawn_timer > spawn_interval:
            self.blocks.append(BlockEnemy(self.player.x, self.player.y, self.speed_multiplier * 0.9))
            self.block_spawn_timer = current_time

    def spawn_line(self):
        if not self.started:
            return
        
        current_time = pygame.time.get_ticks()
        spawn_interval = random.randint(4000, 10000)
        if current_time - self.line_spawn_timer > spawn_interval:
            self.lines.append(LineEnemy(self.speed_multiplier * 1.2))
            self.line_spawn_timer = current_time
    
    def spawn_corner_shooter(self):
        if not self.started:
            return
        
        if self.score > 0 and self.score % 1000 == 0 and len(self.corner_shooters) < 4:
            if not any(shooter for shooter in self.corner_shooters):
                self.corner_shooters.append(CornerShooter(self.player.x, self.player.y))

    def check_collisions(self):
        if not self.started or self.game_over:
            return
        
        for bullet in self.bullets[:]:
            distance = math.hypot(self.player.x - bullet.x, self.player.y - bullet.y)
            if distance < (self.player.size // 2 + bullet.size) and not self.player.immortal:
                self.player.lives -= 1
                self.bullets.remove(bullet)
                
                if self.player.lives <= 0:
                    self.game_over = True
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                else:
                    self.player.immortal = True
                    self.player.immortal_timer = pygame.time.get_ticks()
        
        for block in self.blocks[:]:
            distance = math.hypot(self.player.x - block.x, self.player.y - block.y)
            if distance < (self.player.size/2 + block.size/2) and not self.player.immortal:
                self.player.lives -= 1
                self.blocks.remove(block)
                if self.player.lives <= 0:
                    self.game_over = True
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                else:
                    self.player.immortal = True
                    self.player.immortal_timer = pygame.time.get_ticks()

        for line in self.lines[:]:
            dist = line.point_distance_to_segment(self.player.x, self.player.y)
            if dist < (self.player.size/2 + line.thickness/2) and not self.player.immortal:
                self.player.lives -= 1
                self.lines.remove(line)
                if self.player.lives <= 0:
                    self.game_over = True
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                else:
                    self.player.immortal = True
                    self.player.immortal_timer = pygame.time.get_ticks()
        
        for shooter in self.corner_shooters[:]:
            if shooter.check_collisions(self.player.x, self.player.y, self.player.size, self.player.immortal):
                self.player.lives -= 1
                if self.player.lives <= 0:
                    self.game_over = True
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                else:
                    self.player.immortal = True
                    self.player.immortal_timer = pygame.time.get_ticks()
        
        for powerup in self.powerups[:]:
            distance = math.hypot(self.player.x - powerup.x, self.player.y - powerup.y)
            if distance < (self.player.size // 2 + powerup.size):
                if powerup.type == "immortality":
                    self.player.immortal = True
                    self.player.immortal_timer = pygame.time.get_ticks()
                elif powerup.type == "speed":
                    self.player.speed_boost = True
                    self.player.speed_boost_timer = pygame.time.get_ticks()
                    self.player.color = GREEN
                else:
                    self.player.lives += 1
                
                self.powerups.remove(powerup)
                self.score += 100

    def update(self, keys):
        if self.game_over:
            return
        
        self.player.move(keys)
        self.player.update_timers()
        
        if not self.started:
            return
        
        self.spawn_bullet()
        self.spawn_powerup()
        self.spawn_block()
        self.spawn_line()
        self.spawn_corner_shooter()
        
        for bullet in self.bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                self.score += 1
        
        for block in self.blocks[:]:
            block.move()
            if block.is_off_screen():
                self.blocks.remove(block)
                self.score += 5
        
        for line in self.lines[:]:
            line.move()
            if line.is_off_screen():
                self.lines.remove(line)
                self.score += 5
        
        for shooter in self.corner_shooters:
            shooter.update(self.player.x, self.player.y, self.speed_multiplier)
        
        self.check_collisions()
    
    def draw(self):
        screen.fill(BLACK)
        
        if self.started:
            for bullet in self.bullets:
                bullet.draw()
            
            for powerup in self.powerups:
                powerup.draw()
            
            for block in self.blocks:
                block.draw()
            
            for line in self.lines:
                line.draw()
            
            for shooter in self.corner_shooters:
                shooter.draw()
            
            self.player.draw()
        
        lives_text = self.font.render(f"Lives: {self.player.lives}", True, WHITE)
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, YELLOW)
        
        screen.blit(lives_text, (10, 10))
        screen.blit(score_text, (10, 50))
        screen.blit(high_score_text, (10, 90))
        
        if self.started:
            if self.player.immortal:
                immortal_text = self.font.render("IMMORTAL", True, YELLOW)
                screen.blit(immortal_text, (WIDTH - immortal_text.get_width() - 10, 10))
            
            if self.player.speed_boost:
                speed_text = self.font.render("SPEED BOOST", True, GREEN)
                screen.blit(speed_text, (WIDTH - speed_text.get_width() - 10, 50))
            
            if self.corner_shooters:
                shooter_text = self.small_font.render(f"Corner Shooters: {len(self.corner_shooters)}", True, ORANGE)
                screen.blit(shooter_text, (WIDTH - shooter_text.get_width() - 10, 90))
        
        if self.game_over:
            game_over_text = self.font.render("GAME OVER", True, RED)
            restart_text = self.font.render("Press R to Restart", True, WHITE)
            screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 50))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 10))
        elif not self.started:
            title_text = self.font.render("GO DODGE", True, WHITE)
            instruction_text = self.small_font.render("Use WASD or Arrow Keys to move. Avoid all enemies and collect powerups!", True, WHITE)
            space_text = self.small_font.render("Press SPACE or click START to begin", True, WHITE)
            screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//2 - 150))
            screen.blit(instruction_text, (WIDTH//2 - instruction_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(space_text, (WIDTH//2 - space_text.get_width()//2, HEIGHT//2 - 60))
            
            self.start_button.draw(screen)

def main():
    clock = pygame.time.Clock()
    game = Game()
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game.game_over:
                    game = Game()
                if event.key == pygame.K_SPACE and not game.started and not game.game_over:
                    game.started = True
            
            if not game.started and not game.game_over:
                game.start_button.check_hover(mouse_pos)
                if game.start_button.is_clicked(mouse_pos, event):
                    game.started = True
        
        keys = pygame.key.get_pressed()
        game.update(keys)
        game.draw()
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()