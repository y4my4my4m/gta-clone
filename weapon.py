import pygame
import math

class Bullet:
    def __init__(self, x, y, direction, speed=15):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.radius = 3
        self.lifetime = 120  # frames until bullet disappears
        self.active = True
        
    def update(self):
        self.x += self.speed * math.cos(math.radians(self.direction))
        self.y += self.speed * math.sin(math.radians(self.direction))
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.active = False
            
    def render(self, screen, camera):
        if self.active:
            screen_x = self.x - camera.x
            screen_y = self.y - camera.y
            pygame.draw.circle(screen, (255, 255, 0), (int(screen_x), int(screen_y)), self.radius)
            
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)


class Weapon:
    def __init__(self):
        self.bullets = []
        self.fire_rate = 10  # frames between shots
        self.cooldown = 0
        
    def shoot(self, x, y, direction):
        if self.cooldown <= 0:
            self.bullets.append(Bullet(x, y, direction))
            self.cooldown = self.fire_rate
            return True
        return False
        
    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1
            
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
                
    def render(self, screen, camera):
        for bullet in self.bullets:
            bullet.render(screen, camera)
