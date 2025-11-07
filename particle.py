import pygame
import random
import math

class Particle:
    def __init__(self, x, y, color, velocity_x=None, velocity_y=None, lifetime=30):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        
        # Random velocity if not specified
        if velocity_x is None:
            angle = random.uniform(0, 360)
            speed = random.uniform(1, 4)
            self.velocity_x = speed * math.cos(math.radians(angle))
            self.velocity_y = speed * math.sin(math.radians(angle))
        else:
            self.velocity_x = velocity_x
            self.velocity_y = velocity_y
            
        self.size = random.randint(2, 5)
        self.active = True
        
    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_x *= 0.95  # Friction
        self.velocity_y *= 0.95
        self.lifetime -= 1
        
        if self.lifetime <= 0:
            self.active = False
            
    def render(self, screen, camera):
        if self.active:
            screen_x = int(self.x - camera.x)
            screen_y = int(self.y - camera.y)
            
            # Fade out based on lifetime
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            color_with_alpha = (*self.color, alpha)
            
            # Create a surface for alpha blending
            particle_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color_with_alpha, 
                             (self.size, self.size), self.size)
            screen.blit(particle_surface, (screen_x - self.size, screen_y - self.size))


class ParticleSystem:
    def __init__(self):
        self.particles = []
        
    def create_explosion(self, x, y, count=20, color=(255, 100, 0)):
        """Create an explosion effect"""
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
            
    def create_blood_splatter(self, x, y, count=15):
        """Create a blood splatter effect"""
        for _ in range(count):
            self.particles.append(Particle(x, y, (200, 0, 0), lifetime=40))
            
    def create_muzzle_flash(self, x, y, direction):
        """Create a muzzle flash effect"""
        for _ in range(5):
            offset = random.uniform(-20, 20)
            velocity_x = 3 * math.cos(math.radians(direction + offset))
            velocity_y = 3 * math.sin(math.radians(direction + offset))
            self.particles.append(Particle(x, y, (255, 255, 150), 
                                         velocity_x, velocity_y, lifetime=10))
            
    def update(self):
        for particle in self.particles[:]:
            particle.update()
            if not particle.active:
                self.particles.remove(particle)
                
    def render(self, screen, camera):
        for particle in self.particles:
            particle.render(screen, camera)
