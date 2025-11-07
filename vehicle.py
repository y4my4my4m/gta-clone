import pygame
import math
class Vehicle:
    def __init__(self, x, y, speed):
        self.x = x  # Initial x position
        self.y = y  # Initial y position
        self.pos_x = 0
        self.pos_y = 0
        self.speed = 0
        self.acceleration = 0
        self.brake_acceleration = -0.5  # GTA2-style lighter braking
        self.max_speed = 8  # GTA2 had moderate speeds
        self.max_reverse_speed = -3  # Slower reverse like GTA2
        self.image = pygame.image.load("img/vehicle.png")  # Load the vehicle image
        self.image = pygame.transform.scale(self.image, (125, 76))
        # Update rect after scaling
        self.rect = self.image.get_rect()
        self.rect.centerx = self.x 
        self.rect.centery = self.y
        self.occupied = False  # Whether the car is occupied by a player
        self.direction = 0  # Initial direction in degrees
        self.rotated_image = self.image
        self.turn_speed = 4.0  # GTA2 had tight turning
        self.sliding = False  # Track if car is sliding
        self.x2 = 0
        self.y2 = 0

    def update(self):
        self.rect.centerx = self.x
        self.rect.centery = self.y
        # Update the rect attribute to match the current x and y position
        self.rect.move_ip(self.x - self.rect.x, self.y - self.rect.y)

        # Check if the car is occupied by a player
        if self.occupied:
            # GTA2-style controls
            keys = pygame.key.get_pressed()
            
            # Acceleration and braking (GTA2 style - always responsive)
            if keys[pygame.K_w]:
                self.acceleration = 0.25  # Constant acceleration like GTA2
            elif keys[pygame.K_s]:
                if self.speed > 0.2:
                    # Brake when moving forward
                    self.acceleration = self.brake_acceleration
                else:
                    # Reverse
                    self.acceleration = -0.15
            else:
                # Natural friction when no input (GTA2 coasts a bit)
                self.acceleration = 0
            
            # GTA2-style turning - always works, tighter when moving faster
            if keys[pygame.K_a]:
                if abs(self.speed) > 0.3:
                    # Turn rate increases with speed
                    turn_rate = self.turn_speed * min(1.5, abs(self.speed) / 3)
                    if self.speed > 0:
                        self.direction -= turn_rate
                    else:
                        self.direction += turn_rate  # Reverse turning
                else:
                    # Slow turning when nearly stopped
                    self.direction -= 2
                    
            if keys[pygame.K_d]:
                if abs(self.speed) > 0.3:
                    turn_rate = self.turn_speed * min(1.5, abs(self.speed) / 3)
                    if self.speed > 0:
                        self.direction += turn_rate
                    else:
                        self.direction -= turn_rate
                else:
                    self.direction += 2
            
            # Handbrake (GTA2 style - instant 90 degree turns)
            if keys[pygame.K_LSHIFT] and abs(self.speed) > 1:
                self.sliding = True
                self.speed *= 0.92  # Lose speed while sliding
                # Extra sharp turning while handbraking
                if keys[pygame.K_a]:
                    self.direction -= 6
                if keys[pygame.K_d]:
                    self.direction += 6
            else:
                self.sliding = False
        else:
            self.acceleration = 0
            self.sliding = False

        
        self.speed += self.acceleration
        
        # GTA2-style friction - strong deceleration when not accelerating
        if abs(self.acceleration) < 0.1:
            self.speed *= 0.94  # Stronger friction like GTA2
        else:
            self.speed *= 0.98  # Light friction when accelerating
        
        # Stop completely if very slow (prevents drifting)
        if abs(self.speed) < 0.05:
            self.speed = 0
        
        # Move in direction
        self.x += self.speed * math.cos(math.radians(self.direction))
        self.y += self.speed * math.sin(math.radians(self.direction))
        
        # Limit the speed to the maximum speed
        if self.speed > self.max_speed:
            self.speed = self.max_speed
        elif self.speed < self.max_reverse_speed:
            self.speed = self.max_reverse_speed


        # Rotate the car image
        self.rotated_image = pygame.transform.rotate(self.image, -self.direction)
        # Calculate the center of the rotated image
        center = self.rotated_image.get_rect().center
        self.x2 = self.x - center[0]
        self.y2 = self.y - center[1]
        
    def check_collision(self, other_vehicle):
        """Check if this vehicle collides with another and handle collision"""
        if self.rect.colliderect(other_vehicle.rect):
            # Calculate collision response
            dx = other_vehicle.x - self.x
            dy = other_vehicle.y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance > 0:
                # Normalize
                dx /= distance
                dy /= distance
                
                # Separate vehicles
                overlap = (self.rect.width + other_vehicle.rect.width) / 2 - distance
                if overlap > 0:
                    self.x -= dx * overlap * 0.5
                    self.y -= dy * overlap * 0.5
                    other_vehicle.x += dx * overlap * 0.5
                    other_vehicle.y += dy * overlap * 0.5
                    
                # Transfer momentum (simplified)
                self_speed = self.speed
                other_speed = other_vehicle.speed
                
                # Both vehicles bounce back
                self.speed *= -0.3
                other_vehicle.speed *= -0.3
                
                return True
        return False

        # # Keep the car within the bounds of the screen
        # if self.x < 0:
        #     self.x = 0
        # if self.x > 1024:# - self.image.get_width():
        #     self.x = 1024# - self.image.get_width()
        # if self.y < 0:
        #     self.y = 0
        # if self.y > 720:# - self.image.get_height():
        #     self.y = 720# - self.image.get_height()

    def render(self, screen, camera):
        # Get screen coordinates
        screen_x = self.x - camera.x
        screen_y = self.y - camera.y
        
        # Rotate image
        rotated_image = pygame.transform.rotate(self.image, -self.direction)
        
        # Get the rect of the rotated image
        rotated_rect = rotated_image.get_rect(center=(screen_x + self.rect.width/2, 
                                                    screen_y + self.rect.height/2))
        
        # Draw the vehicle
        screen.blit(rotated_image, rotated_rect.topleft)
