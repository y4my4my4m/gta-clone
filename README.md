# GTA-Clone

A top-down open-world action game inspired by classic GTA games, built with Pygame.

## Features

### Gameplay Mechanics
- 🎮 **Open World** - Explore a large map based on Liberty City
- 🔫 **Weapon System** - Shoot with mouse, unlimited ammo
- 🚗 **Vehicle System** - Drive cars with improved physics and drifting
- 💰 **Money System** - Earn money by eliminating enemies
- ⭐ **Wanted System** - 5-star wanted level, police chase you
- ❤️ **Health System** - Take damage and respawn when killed
- 🎆 **Particle Effects** - Blood splatters, explosions, muzzle flashes
- 🗺️ **Minimap** - See your position and nearby entities

### Gameplay Elements
- **NPCs** - 20 pedestrians wandering the city
- **Vehicles** - 15 drivable cars scattered around the map
- **Police** - Spawn based on wanted level and actively chase you
- **Combat** - Shoot NPCs and police, they shoot back!

## How to run

1. `pip install pygame`
2. `python main.py`

## Controls

### On Foot
- **W/A/S/D** - Move player
- **Mouse** - Aim direction
- **Left Click** - Shoot weapon
- **Space** - Enter/Exit vehicle
- **1** - Toggle debug mode

### In Vehicle
- **W** - Accelerate forward
- **S** - Brake/Reverse
- **A/D** - Turn (only works when moving)
- **Left Shift** - Handbrake drift
- **Space** - Exit vehicle

## Gameplay Tips
- 💵 Earn money by eliminating NPCs ($10-50) or police ($100)
- ⚠️ Higher wanted levels spawn more aggressive police
- 🚗 Use vehicles for faster movement and ramming enemies
- ❤️ Watch your health - you respawn when it reaches 0 but lose wanted level
- 🔫 Police bullets deal 10 damage each
- 🏎️ Drift around corners with Left Shift for better control at high speeds
- 🎯 Shooting or hitting NPCs increases wanted level
- 🌟 Wanted level decreases slowly over time

## Technical Details
- Built with Pygame
- Camera system follows player/vehicle dynamically
- World coordinates vs screen coordinates rendering system
- Particle system for visual feedback
- HUD with health bar, money counter, wanted stars, and speedometer
- Collision detection for bullets, vehicles, and NPCs
- AI police that pursue and shoot at the player

Enjoy the chaos!
