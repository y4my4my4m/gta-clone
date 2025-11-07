import pygame
import random
import math

class Police:
    def __init__(self, x, y, game, target):
        self.x = x
        self.y = y
        self.game = game
        self.target = target  # The player
        self.speed = 3.5  # Slightly faster than player
        self.image = pygame.image.load("img/npc.png")  # Reuse NPC image for now
        # Tint it blue to differentiate
        self.image = self.image.copy()
        self.image.fill((0, 0, 255, 100), special_flags=pygame.BLEND_RGBA_MULT)
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.direction = 0
        self.rotated_image = self.image
        self.health = 100
        self.max_health = 100
        self.shoot_cooldown = 0
        self.shoot_rate = 60  # Frames between shots
        self.active = True
        
    def update(self):
        if not self.active:
            return
            
        # Calculate direction to target
        if self.target.in_car:
            target_x = self.target.car.x
            target_y = self.target.car.y
        else:
            target_x = self.target.world_x
            target_y = self.target.world_y
            
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            # Move towards target
            self.direction = math.degrees(math.atan2(dy, dx))
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
            
            # Shoot at player if close enough
            if distance < 300:
                self.shoot_cooldown -= 1
                if self.shoot_cooldown <= 0:
                    self.shoot()
                    self.shoot_cooldown = self.shoot_rate
        
        # Check for bullet collisions
        for bullet in self.game.player.weapon.bullets[:]:
            bullet_rect = bullet.get_rect()
            if self.rect.colliderect(bullet_rect):
                self.health -= 35
                bullet.active = False
                if bullet in self.game.player.weapon.bullets:
                    self.game.player.weapon.bullets.remove(bullet)
                self.game.particle_system.create_blood_splatter(self.x, self.y)
                
                if self.health <= 0:
                    self.active = False
                    self.game.player.add_money(100)
                    self.game.particle_system.create_explosion(self.x, self.y)
                    return
        
        # Check for vehicle collisions
        for vehicle in self.game.vehicles:
            if self.rect.colliderect(vehicle.rect) and abs(vehicle.speed) > 1.5:
                self.active = False
                self.game.player.add_money(100)
                self.game.particle_system.create_blood_splatter(self.x, self.y, count=30)
                self.game.particle_system.create_explosion(self.x, self.y)
                return
        
        # Rotate the image
        self.rotated_image = pygame.transform.rotate(self.image, -self.direction)
        center = self.rotated_image.get_rect().center
        rect_x = self.x - center[0]
        rect_y = self.y - center[1]
        self.rect.move_ip(rect_x - self.rect.x, rect_y - self.rect.y)
        
    def shoot(self):
        """Police shoots at player"""
        # Add bullet to game (we'll handle this differently than player)
        angle = self.direction
        bullet_speed = 10
        bullet_x = self.x + 30 * math.cos(math.radians(angle))
        bullet_y = self.y + 30 * math.sin(math.radians(angle))
        
        # Create a simple projectile that damages player
        self.game.police_bullets.append({
            'x': bullet_x,
            'y': bullet_y,
            'angle': angle,
            'speed': bullet_speed,
            'lifetime': 100
        })
        
    def render(self, screen, camera):
        if self.active:
            screen_x = self.x - camera.x
            screen_y = self.y - camera.y
            screen.blit(self.rotated_image, (screen_x, screen_y))
            
            # Draw health bar
            if self.health < self.max_health:
                bar_width = 40
                bar_height = 4
                health_ratio = self.health / self.max_health
                pygame.draw.rect(screen, (255, 0, 0), 
                               (screen_x, screen_y - 10, bar_width, bar_height))
                pygame.draw.rect(screen, (0, 255, 0), 
                               (screen_x, screen_y - 10, bar_width * health_ratio, bar_height))
