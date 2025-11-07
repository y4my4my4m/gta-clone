import pygame
import math

class PoliceCar:
    def __init__(self, x, y, game, target):
        self.x = x
        self.y = y
        self.game = game
        self.target = target
        self.speed = 0
        self.acceleration = 0
        self.brake_acceleration = -0.8
        self.max_speed = 10  # Faster than regular cars
        self.max_reverse_speed = -5
        
        # Load and tint vehicle image blue for police
        self.image = pygame.image.load("img/vehicle.png")
        self.image = pygame.transform.scale(self.image, (125, 76))
        # Tint it blue
        blue_tint = pygame.Surface(self.image.get_size())
        blue_tint.fill((0, 0, 255))
        self.image.blit(blue_tint, (0, 0), special_flags=pygame.BLEND_MULT)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = self.x
        self.rect.centery = self.y
        self.direction = 0
        self.rotated_image = self.image
        self.active = True
        self.health = 150
        self.shoot_cooldown = 0
        self.shoot_rate = 60
        self.cop_inside = None  # The cop that exits the car
        
    def should_exit_car(self):
        """Decide if cop should exit car (when player is on foot and close)"""
        if self.target.in_car:
            return False
            
        # Get target position
        target_x = self.target.world_x
        target_y = self.target.world_y
        
        # Calculate distance
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Exit if player is on foot and we're close
        return distance < 200
        
    def update(self):
        if not self.active:
            return
        
        # Check if cop should exit car
        if self.should_exit_car():
            # Create on-foot police and mark this car as inactive
            from police import Police
            new_cop = Police(self.x, self.y, self.game, self.target)
            self.game.police.append(new_cop)
            self.active = False
            return
            
        # Get target position
        if self.target.in_car:
            target_x = self.target.car.x
            target_y = self.target.car.y
        else:
            target_x = self.target.world_x
            target_y = self.target.world_y
            
        # Calculate direction to target
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            target_angle = math.degrees(math.atan2(dy, dx))
            
            # Smoothly turn towards target
            angle_diff = target_angle - self.direction
            # Normalize angle difference to -180 to 180
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
                
            # Turn based on speed
            turn_speed = min(5, abs(self.speed) * 2)
            if angle_diff > 5:
                self.direction += turn_speed
            elif angle_diff < -5:
                self.direction -= turn_speed
            else:
                self.direction = target_angle
            
            # Accelerate towards target
            if distance > 200:
                self.acceleration = 0.4
            elif distance > 100:
                self.acceleration = 0.2
            else:
                self.acceleration = 0
                
            # Shoot if close enough
            if distance < 400:
                self.shoot_cooldown -= 1
                if self.shoot_cooldown <= 0:
                    self.shoot()
                    self.shoot_cooldown = self.shoot_rate
        
        # Update speed and position
        self.speed += self.acceleration
        self.speed *= 0.98  # Friction
        
        # Limit speed
        if self.speed > self.max_speed:
            self.speed = self.max_speed
        elif self.speed < self.max_reverse_speed:
            self.speed = self.max_reverse_speed
            
        # Move in direction
        self.x += self.speed * math.cos(math.radians(self.direction))
        self.y += self.speed * math.sin(math.radians(self.direction))
        
        # Check for bullet collisions
        for bullet in self.game.player.weapon.bullets[:]:
            bullet_rect = bullet.get_rect()
            if self.rect.colliderect(bullet_rect):
                self.health -= 25
                bullet.active = False
                if bullet in self.game.player.weapon.bullets:
                    self.game.player.weapon.bullets.remove(bullet)
                self.game.particle_system.create_explosion(self.x, self.y, count=10)
                
                if self.health <= 0:
                    self.active = False
                    self.game.player.add_money(200)
                    self.game.particle_system.create_explosion(self.x, self.y, count=40)
                    return
        
        # Update rect
        self.rotated_image = pygame.transform.rotate(self.image, -self.direction)
        center = self.rotated_image.get_rect().center
        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y)
        
    def shoot(self):
        """Police car shoots at player"""
        angle = self.direction
        bullet_speed = 12
        bullet_x = self.x + 50 * math.cos(math.radians(angle))
        bullet_y = self.y + 50 * math.sin(math.radians(angle))
        
        self.game.police_bullets.append({
            'x': bullet_x,
            'y': bullet_y,
            'angle': angle,
            'speed': bullet_speed,
            'lifetime': 100
        })
        self.game.particle_system.create_muzzle_flash(bullet_x, bullet_y, angle)
        
    def render(self, screen, camera):
        if self.active:
            screen_x = self.x - camera.x
            screen_y = self.y - camera.y
            
            rotated_rect = self.rotated_image.get_rect(center=(screen_x, screen_y))
            screen.blit(self.rotated_image, rotated_rect.topleft)
            
            # Draw health bar if damaged
            if self.health < 150:
                bar_width = 60
                bar_height = 5
                health_ratio = self.health / 150
                pygame.draw.rect(screen, (100, 0, 0), 
                               (screen_x - 30, screen_y - 50, bar_width, bar_height))
                pygame.draw.rect(screen, (0, 255, 0), 
                               (screen_x - 30, screen_y - 50, bar_width * health_ratio, bar_height))
