import pygame
import sys
import math

pygame.init()
screen = pygame.display.set_mode((1000, 600))
pygame.display.set_caption("Arı Kontrol Paneli")

bee_img = pygame.image.load(r"C:\Users\Fatih\Desktop\bee_tracking\BeeNET-main\bee.png")
bee_img = pygame.transform.scale(bee_img, (40, 40))

electorde_img_1 = pygame.image.load(r"C:\Users\Fatih\Desktop\bee_tracking\BeeNET-main\electrode_1.png")
electorde_img_2 = pygame.image.load(r"C:\Users\Fatih\Desktop\bee_tracking\BeeNET-main\electrode_2.png")
electrode_scaled_1 = pygame.transform.scale(electorde_img_1, (90, 90))
electrode_scaled_2 = pygame.transform.scale(electorde_img_2, (90, 90))

rotated_electrode_1 = pygame.transform.rotate(electrode_scaled_2, 215)
rotated_electrode_2 = pygame.transform.rotate(electrode_scaled_2, 270)

large_bee_img_original = pygame.transform.scale(bee_img, (120, 120))
rotated_large_bee = pygame.transform.rotate(large_bee_img_original, 90)

clock = pygame.time.Clock()

x, y = 300, 300
direction = 0.0
speed = 5
rotation_step = 5.0

buttons = {
    "6": pygame.Rect(820, 475, 150, 50),
    "4": pygame.Rect(620, 475, 150, 50)
}
font = pygame.font.SysFont(None, 36)
button_press_time = {"6": 0, "4": 0}
keys_held = set()

electrode_1_V = 0.0
electrode_2_V = 0.0
electrode_step = 0.025
electrode_max = 1.5

def draw_bee(x, y, direction):
    rotated_img = pygame.transform.rotate(bee_img, direction)
    rect = rotated_img.get_rect(center=(x + 20, y + 20))
    screen.blit(rotated_img, rect.topleft)

def draw_large_bee():
    rect = rotated_large_bee.get_rect(center=(800, 150))
    screen.blit(rotated_large_bee, rect.topleft)

def draw_light(center_x, center_y):
    pygame.draw.circle(screen, (255, 60, 60), (center_x, center_y), 8)

    glow_surface = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (255, 50, 50, 50), (20, 20), 18)
    pygame.draw.circle(glow_surface, (255, 0, 0, 30), (20, 20), 12)

    screen.blit(glow_surface, (center_x - 20, center_y - 20))

def draw_electrode_1():
    rect = rotated_electrode_1.get_rect(center=(820, 105))
    screen.blit(rotated_electrode_1, rect.topleft)
    if "4" in keys_held:
        draw_light(740, 90) 

def draw_electrode_2():
    rect = rotated_electrode_2.get_rect(center=(770, 120))
    screen.blit(rotated_electrode_2, rect.topleft)
    if "6" in keys_held:
         draw_light(830, 65)


def draw_buttons():
    current_time = pygame.time.get_ticks()
    for key, rect in buttons.items():
        color = (50, 50, 150) if current_time - button_press_time[key] < 300 else (100, 100, 250)
        pygame.draw.rect(screen, color, rect)
        label = font.render(key, True, (255, 255, 255))
        label_rect = label.get_rect(center=rect.center)
        screen.blit(label, label_rect)

def draw_electrode_values():
    text1 = font.render(f"Elektrot 1: {electrode_1_V:.2f} V", True, (0, 0, 0))
    text2 = font.render(f"Elektrot 2: {electrode_2_V:.2f} V", True, (0, 0, 0))
    screen.blit(text1, (620, 300))
    screen.blit(text2, (620, 340))

def move_bee(direction, x, y, speed):
    rad = math.radians(direction)
    x += speed * math.cos(rad)
    y -= speed * math.sin(rad)
    x = max(0, min(560, x))
    y = max(0, min(560, y))
    return x, y

while True:
    screen.fill((200, 255, 200))

    pygame.draw.rect(screen, (230, 255, 230), (0, 0, 600, 600))
    pygame.draw.rect(screen, (50, 50, 50), (600, 400, 400, 200))
    pygame.draw.rect(screen, (240, 240, 240), (600, 0, 400, 400))

    draw_large_bee()
    draw_electrode_1()
    draw_electrode_2()
    draw_bee(x, y, direction)
    draw_buttons()
    draw_electrode_values()
    x, y = move_bee(direction, x, y, speed)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_6:
                direction = (direction + rotation_step) % 360
                button_press_time["6"] = pygame.time.get_ticks()
                keys_held.add("6")
            elif event.key == pygame.K_4:
                direction = (direction - rotation_step) % 360
                button_press_time["4"] = pygame.time.get_ticks()
                keys_held.add("4")

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_6:
                keys_held.discard("6")
            elif event.key == pygame.K_4:
                keys_held.discard("4")

    if "6" in keys_held:
        if electrode_2_V < electrode_max:
            direction = (direction - rotation_step) % 360
        electrode_2_V = min(electrode_max, electrode_2_V + electrode_step)
    else:
        electrode_2_V = max(0.0, electrode_2_V - electrode_step)

    if "4" in keys_held:
        if electrode_1_V < electrode_max:
            direction = (direction + rotation_step) % 360
        electrode_1_V = min(electrode_max, electrode_1_V + electrode_step)
    else:
        electrode_1_V = max(0.0, electrode_1_V - electrode_step)

    pygame.display.flip()
    clock.tick(30)