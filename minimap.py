import pygame

class Minimap:
    def __init__(self, x, y, width, height, world_width, world_height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.world_width = world_width
        self.world_height = world_height
        self.scale_x = width / world_width
        self.scale_y = height / world_height
        
    def world_to_minimap(self, world_x, world_y):
        """Convert world coordinates to minimap coordinates"""
        minimap_x = self.x + (world_x * self.scale_x)
        minimap_y = self.y + (world_y * self.scale_y)
        return int(minimap_x), int(minimap_y)
    
    def render(self, screen, player, vehicles, npcs, police, police_cars=None):
        """Render the minimap"""
        # Draw background
        pygame.draw.rect(screen, (20, 20, 20, 180), 
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, (255, 255, 255), 
                        (self.x, self.y, self.width, self.height), 2)
        
        # Draw vehicles
        for vehicle in vehicles:
            vx, vy = self.world_to_minimap(vehicle.x, vehicle.y)
            color = (200, 200, 0) if vehicle.occupied else (100, 100, 100)
            pygame.draw.circle(screen, color, (vx, vy), 2)
        
        # Draw NPCs
        for npc in npcs:
            if not npc.dead:
                nx, ny = self.world_to_minimap(npc.x, npc.y)
                pygame.draw.circle(screen, (0, 255, 0), (nx, ny), 1)
        
        # Draw on-foot police
        for cop in police:
            if cop.active:
                px, py = self.world_to_minimap(cop.x, cop.y)
                pygame.draw.circle(screen, (0, 150, 255), (px, py), 3)
        
        # Draw police cars (brighter blue)
        if police_cars:
            for cop_car in police_cars:
                if cop_car.active:
                    cx, cy = self.world_to_minimap(cop_car.x, cop_car.y)
                    pygame.draw.circle(screen, (0, 100, 255), (cx, cy), 4)
        
        # Draw player
        if player.in_car:
            player_x, player_y = player.car.x, player.car.y
        else:
            player_x, player_y = player.world_x, player.world_y
        
        px, py = self.world_to_minimap(player_x, player_y)
        pygame.draw.circle(screen, (255, 0, 0), (px, py), 4)
        
        # Draw direction indicator
        import math
        direction = player.direction if not player.in_car else player.car.direction
        dx = math.cos(math.radians(direction)) * 8
        dy = math.sin(math.radians(direction)) * 8
        pygame.draw.line(screen, (255, 0, 0), (px, py), (px + dx, py + dy), 2)
