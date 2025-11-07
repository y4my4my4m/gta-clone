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
        self.brake_acceleration = -0.8  # Negative value for braking
        self.max_speed = 8  # Increased max speed for more fun
        self.max_reverse_speed = -4  # Max reverse speed
        self.image = pygame.image.load("img/vehicle.png")  # Load the vehicle image
        self.image = pygame.transform.scale(self.image, (125, 76))
        # Update rect after scaling
        self.rect = self.image.get_rect()
        self.rect.centerx = self.x 
        self.rect.centery = self.y
        self.occupied = False  # Whether the car is occupied by a player
        self.direction = 0  # Initial direction in degrees
        self.rotated_image = self.image
        self.drift_factor = 0  # Add drift mechanics
        self.x2 = 0
        self.y2 = 0

    def update(self):
        self.rect.centerx = self.x
        self.rect.centery = self.y
        # Update the rect attribute to match the current x and y position
        self.rect.move_ip(self.x - self.rect.x, self.y - self.rect.y)

        # Check if the car is occupied by a player
        if self.occupied:
            # Update the car's position based on the player's input
            keys = pygame.key.get_pressed()
            
            # Improved turning - only allow when moving
            turning_ability = abs(self.speed) / 2
            if abs(self.speed) > 0.5:  # Only allow turning if the car is moving
                if keys[pygame.K_a]:
                    self.direction -= turning_ability * 2
                if keys[pygame.K_d]:
                    self.direction += turning_ability * 2
            
            # Update the car's acceleration based on the player's input
            if keys[pygame.K_w]:
                self.acceleration += 0.3  # Faster acceleration
            elif keys[pygame.K_s]:
                if self.speed > 0:
                    self.acceleration = self.brake_acceleration  # Apply braking
                else:
                    self.acceleration -= 0.2  # Reverse
            else:
                self.acceleration *= 0.85  # Gradual deceleration
                
            # Handbrake drift
            if keys[pygame.K_LSHIFT] and abs(self.speed) > 2:
                self.drift_factor = 0.5
                self.speed *= 0.95  # Slow down during drift
            else:
                self.drift_factor *= 0.9
        else:
            self.acceleration *= 0.9  # Reset acceleration if not occupied
            self.drift_factor *= 0.9

        
        self.speed += self.acceleration
        self.x += self.speed * math.cos(math.radians(self.direction))
        self.y += self.speed * math.sin(math.radians(self.direction))
        
        # Apply friction to slow down the car
        self.speed *= 0.98
        
        # Limit the speed to the maximum speed
        if self.speed > self.max_speed:
            self.speed = self.max_speed
        elif self.speed < self.max_reverse_speed:
            self.speed = self.max_reverse_speed
            
        # Limit acceleration
        self.acceleration = min(1.5, self.acceleration)
        self.acceleration = max(-1, self.acceleration)


        # Rotate the car image
        self.rotated_image = pygame.transform.rotate(self.image, -self.direction)
        # Calculate the center of the rotated image
        center = self.rotated_image.get_rect().center
        self.x2 = self.x - center[0]
        self.y2 = self.y - center[1]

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
