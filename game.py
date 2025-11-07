from player import Player
from vehicle import Vehicle
from camera import Camera
from npc import NPC
from background import Background
from particle import ParticleSystem
from police import Police
from police_car import PoliceCar
from minimap import Minimap
import random
import pygame
class Game:
    def __init__(self, screen_width, screen_height):
        # Initialize game state variables
        self.player = Player(screen_width/2, screen_height/2)  # Create a player object
        self.enemies = []  # Create a list to store enemy objects
        
        # Create multiple NPCs
        self.npcs = []
        for i in range(20):  # Spawn 20 NPCs
            x = random.randint(100, 18000)
            y = random.randint(100, 18000)
            self.npcs.append(NPC(x, y, 2, self))
        
        self.items = []  # Create a list to store item objects
        self.score = 0  # Initialize the score
        
        # Create multiple vehicles
        self.vehicles = []
        for i in range(15):  # Spawn 15 vehicles
            x = random.randint(200, 18000)
            y = random.randint(200, 18000)
            self.vehicles.append(Vehicle(x, y, 5))
        
        self.camera = Camera(screen_width, screen_height, 4640*4, 4672*4)
        self.background = Background(0, 0, 4640*4, 4672*4, "img/libertycity.png")
        
        # New gameplay systems
        self.particle_system = ParticleSystem()
        self.police = []  # Police that chase the player
        self.police_cars = []  # Police cars that chase the player
        self.police_bullets = []  # Bullets from police
        self.spawn_timer = 0
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Minimap
        self.minimap = Minimap(screen_width - 210, 10, 200, 200, 
                               4640*4, 4672*4)

    def update(self):
        # Spawn police based on wanted level
        wanted_level = int(self.player.wanted_level)
        max_police = wanted_level * 2
        total_police = len(self.police) + len(self.police_cars)
        
        if total_police < max_police:
            self.spawn_timer += 1
            if self.spawn_timer > 120:  # Spawn every 2 seconds
                # 70% chance to spawn police car, 30% chance for on-foot police
                if random.random() < 0.7:
                    self.spawn_police_car()
                else:
                    self.spawn_police()
                self.spawn_timer = 0
        
        # Update camera position based on vehicle if player is in car
        if self.player.in_car:
            car = self.player.car
            self.camera.update(car.x, car.y)
        else:
            self.camera.update(self.player.world_x, self.player.world_y)

        # Update game objects
        self.player.update(self.camera)
        
        for vehicle in self.vehicles:
            vehicle.update()
        
        # Check vehicle-to-vehicle collisions
        for i, vehicle in enumerate(self.vehicles):
            for other_vehicle in self.vehicles[i+1:]:
                vehicle.check_collision(other_vehicle)
            
        for npc in self.npcs[:]:
            npc.update()
            if npc.dead:
                # Respawn NPC elsewhere after some time
                if random.random() < 0.001:  # Small chance to respawn
                    npc.x = random.randint(100, 18000)
                    npc.y = random.randint(100, 18000)
                    npc.dead = False
                    npc.health = npc.max_health
        
        # Update police
        for cop in self.police[:]:
            cop.update()
            if not cop.active:
                self.police.remove(cop)
        
        # Update police cars
        for cop_car in self.police_cars[:]:
            cop_car.update()
            if not cop_car.active:
                self.police_cars.remove(cop_car)
        
        # Update police bullets
        for bullet in self.police_bullets[:]:
            bullet['x'] += bullet['speed'] * pygame.math.Vector2(1, 0).rotate(-bullet['angle']).x
            bullet['y'] += bullet['speed'] * pygame.math.Vector2(1, 0).rotate(-bullet['angle']).y
            bullet['lifetime'] -= 1
            
            # Check collision with player
            if not self.player.in_car:
                player_rect = pygame.Rect(self.player.world_x - 16, self.player.world_y - 16, 32, 32)
                bullet_rect = pygame.Rect(bullet['x'] - 3, bullet['y'] - 3, 6, 6)
                if player_rect.colliderect(bullet_rect):
                    if self.player.take_damage(10):
                        self.particle_system.create_blood_splatter(self.player.world_x, self.player.world_y, count=10)
                    self.police_bullets.remove(bullet)
                    continue
            
            if bullet['lifetime'] <= 0:
                self.police_bullets.remove(bullet)
        
        # Update particle system
        self.particle_system.update()
        
        # Check if player is dead
        if self.player.health <= 0:
            self.respawn_player()
    
    def spawn_police(self):
        """Spawn police near the player but off-screen"""
        if self.player.in_car:
            px, py = self.player.car.x, self.player.car.y
        else:
            px, py = self.player.world_x, self.player.world_y
        
        # Spawn off-screen
        angle = random.uniform(0, 360)
        distance = random.uniform(800, 1200)
        x = px + distance * pygame.math.Vector2(1, 0).rotate(angle).x
        y = py + distance * pygame.math.Vector2(1, 0).rotate(angle).y
        
        self.police.append(Police(x, y, self, self.player))
    
    def spawn_police_car(self):
        """Spawn police car near the player but off-screen"""
        if self.player.in_car:
            px, py = self.player.car.x, self.player.car.y
        else:
            px, py = self.player.world_x, self.player.world_y
        
        # Spawn off-screen
        angle = random.uniform(0, 360)
        distance = random.uniform(800, 1200)
        x = px + distance * pygame.math.Vector2(1, 0).rotate(angle).x
        y = py + distance * pygame.math.Vector2(1, 0).rotate(angle).y
        
        self.police_cars.append(PoliceCar(x, y, self, self.player))
    
    def respawn_player(self):
        """Respawn player with reset stats"""
        self.player.health = self.player.max_health
        self.player.wanted_level = 0
        self.player.world_x = self.screen_width / 2
        self.player.world_y = self.screen_height / 2
        self.player.in_car = False
        self.player.car = None
        self.player.hidden = False
        self.police.clear()
        self.police_cars.clear()
        self.police_bullets.clear()

    def render(self, screen):
        # Clear the screen
        screen.fill((50, 50, 50))

        self.background.render(screen, self.camera)
        
        # Render particles (under everything)
        self.particle_system.render(screen, self.camera)
        
        # Render the player
        self.player.render(screen, self.camera)

        # Render vehicles
        for vehicle in self.vehicles:
            vehicle.render(screen, self.camera)

        # Update the positions and states of NPCs
        for npc in self.npcs:
            npc.render(screen, self.camera)
        
        # Render police
        for cop in self.police:
            cop.render(screen, self.camera)
        
        # Render police cars
        for cop_car in self.police_cars:
            cop_car.render(screen, self.camera)
        
        # Render police bullets
        for bullet in self.police_bullets:
            screen_x = bullet['x'] - self.camera.x
            screen_y = bullet['y'] - self.camera.y
            pygame.draw.circle(screen, (255, 0, 0), (int(screen_x), int(screen_y)), 3)
        
        # Render HUD
        self.render_hud(screen)
        
        # Render minimap
        self.minimap.render(screen, self.player, self.vehicles, self.npcs, self.police, self.police_cars)
    
    def render_hud(self, screen):
        """Render heads-up display"""
        font = pygame.font.Font(None, 32)
        small_font = pygame.font.Font(None, 24)
        
        # Health bar
        bar_width = 200
        bar_height = 20
        health_ratio = self.player.health / self.player.max_health
        pygame.draw.rect(screen, (100, 0, 0), (20, 20, bar_width, bar_height))
        pygame.draw.rect(screen, (255, 0, 0), (20, 20, bar_width * health_ratio, bar_height))
        pygame.draw.rect(screen, (255, 255, 255), (20, 20, bar_width, bar_height), 2)
        
        health_text = small_font.render(f"Health: {int(self.player.health)}", True, (255, 255, 255))
        screen.blit(health_text, (25, 22))
        
        # Money
        money_text = font.render(f"${self.player.money}", True, (0, 255, 0))
        screen.blit(money_text, (20, 50))
        
        # Wanted level (stars)
        wanted_text = small_font.render("Wanted:", True, (255, 255, 255))
        screen.blit(wanted_text, (20, 90))
        
        star_count = int(self.player.wanted_level)
        for i in range(5):
            color = (255, 215, 0) if i < star_count else (50, 50, 50)
            # Draw star shape (simplified as filled circle)
            pygame.draw.circle(screen, color, (100 + i * 25, 100), 8)
        
        # Ammo/weapon info
        ammo_text = small_font.render(f"Bullets: Unlimited", True, (255, 255, 255))
        screen.blit(ammo_text, (20, 120))
        
        # Speed (if in car)
        if self.player.in_car:
            speed = abs(self.player.car.speed) * 10
            speed_text = font.render(f"Speed: {int(speed)} mph", True, (255, 255, 255))
            screen.blit(speed_text, (screen.get_width() - 250, 20))