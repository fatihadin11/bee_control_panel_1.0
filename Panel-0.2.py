import pygame
import sys
import math

pygame.init()
screen = pygame.display.set_mode((1200, 600))
pygame.display.set_caption("Bee Simulation")
clock = pygame.time.Clock()

# Renkler
WHITE = (255, 255, 255)
DARK_GRAY = (50, 50, 50)
LIGHT_GREEN = (230, 255, 230)
LIGHT_GRAY = (240, 240, 240)

# Görseller
bee_img_original = pygame.image.load(r"C:\Users\Fatih\Desktop\bee_tracking\BeeNET-main\bee.png")
bee_img_original = pygame.transform.scale(bee_img_original, (60, 60))
large_bee_img_original = pygame.transform.scale(bee_img_original, (110, 110))

# Başlangıç konumu ve açı
bee_x, bee_y = 300, 300
x, y = 300, 300
vx, vy = 0, 0
vz = 0
z = 0
bee_angle = 0
bee_angle_speed = 0  # Açısal hız
angular_friction = 0.9  # Açısal sürtünme katsayısı

# Fizik parametreleri
m = 1.0  # kütle
k = 0.1  # sürtünme katsayısı
acceleration_magnitude = 0.4
rotation_speed = 0.3
z_acceleration = 0.05
z_friction = 0.1

font = pygame.font.SysFont(None, 28)

WIDTH, HEIGHT = 600, 600  # Sol alandaki haritanın boyutu

# Harita yüksekliği fonksiyonu (birkaç tepe oluşturmak için)
def get_ground_height(x, y):
    # Birkaç tepe için toplanmış sinüs dalgaları
    return (
        50 * math.exp(-((x - 150) ** 2 + (y - 300) ** 2) / (2 * 2000)) +
        40 * math.exp(-((x - 400) ** 2 + (y - 200) ** 2) / (2 * 800)) +
        50 * math.exp(-((x - 300) ** 2 + (y - 500) ** 2) / (2 * 2400))
    )

# Terrain matrisi (yükseklikleri saklamak için)
terrain = [[get_ground_height(i, j) for i in range(WIDTH)] for j in range(HEIGHT)]

def draw_terrain():
    max_height = 100  # Tepe yüksekliği için referans değer
    for i in range(0, WIDTH, 5):
        for j in range(0, HEIGHT, 5):
            h = terrain[j][i]
            # Normalleştirilmiş yükseklik (0.0 - 1.0 arası)
            t = min(1.0, h / max_height)
            # Renk geçişi: açık yeşil (başlangıç) → kırmızı (zirve)
            r = int(255 * t**1.5)  # daha hızlı artış → daha kırmızı
            g = int(255 * (1 - t)**1.5)  # daha hızlı düşüş → daha az yeşil
            b = int(80 * (1 - t))  # maviyi biraz daha azalt
            color = (r, g, b)
            pygame.draw.rect(screen, color, (i, j, 10, 10))

def draw_large_bee():
    rect = large_bee_img_original.get_rect(center=(900, 100))
    screen.blit(large_bee_img_original, rect)

def draw_buttons(pressed_keys):
    button_font = pygame.font.SysFont(None, 40)

    # Tuş: (tuş kodu, x, y, label)
    buttons = [
        (pygame.K_4, 800, 450, "4"),
        (pygame.K_6, 1000, 450, "6"),
        (pygame.K_8, 900, 350, "8"),
        (pygame.K_5, 900, 450, "5"),
        (pygame.K_2, 900, 550, "2"),
    ]

    for key, x, y, label in buttons:
        if pressed_keys[key]:
            color = (120, 120, 255)  # Mavi ton (basılınca)
        else:
            color = (180, 180, 180)  # Normal gri

        pygame.draw.rect(screen, color, (x, y, 60, 60))
        screen.blit(button_font.render(label, True, (0, 0, 0)), (x + 20, y + 20))

def draw_info():
    z_text = font.render(f"Z Height: {int(z)}", True, (0, 0, 0))
    screen.blit(z_text, (20, 10))

running = True
while running:
    screen.fill(WHITE)

    # Ekran bölmeleri
    pygame.draw.rect(screen, LIGHT_GREEN, (0, 0, 600, 600))  # sol alan
    pygame.draw.rect(screen, DARK_GRAY, (600, 300, 600, 600))  # buton alanı
    pygame.draw.rect(screen, LIGHT_GRAY, (600, 0, 600, 300))  # sağ alan


    keys = pygame.key.get_pressed()

    draw_terrain()
    draw_buttons(keys)
    draw_info()

    # Tuşlar
    if keys[pygame.K_4]:
        bee_angle_speed += rotation_speed
    if keys[pygame.K_6]:
        bee_angle_speed -= rotation_speed

    #EKLEME   Açısal sürtünme uygulama
    bee_angle_speed *= angular_friction
    bee_angle += bee_angle_speed

    # Engel yüksekliğine göre hareket kısıtlaması
    ground_z = get_ground_height(x, y)

    # Eğer yükseklik engelden düşükse hareketi durdur
    if z < ground_z + 5:
        vx = 0
        vy = 0
    else:
        if keys[pygame.K_8]:
            fx = acceleration_magnitude * math.cos(math.radians(-bee_angle))
            fy = acceleration_magnitude * math.sin(math.radians(-bee_angle))
            vx += (fx - k * vx) / m
            vy += (fy - k * vy) / m
        else:
            vx *= (1 - k)
            vy *= (1 - k)

    #EKLEME 
    bee_x += vx
    bee_y += vy

    bee_x = max(25, min(575, bee_x))
    bee_y = max(25, min(575, bee_y))

    # Yükselme / alçalma
    if keys[pygame.K_5]:
        fz = z_acceleration
        vz += (fz - z_friction * vz) / m
    elif keys[pygame.K_2]:
        fz = -z_acceleration
        vz += (fz - z_friction * vz) / m
    else:
        vz *= (1 - z_friction)

    # Konum güncelleme
    x += vx
    y += vy
    z += vz

    # Zemin altına inmesin
    if z < ground_z:
        z = ground_z
        vz = 0
    # Yükselme sınırı
    if z >= 55:
        z = 55
        vz = 0    

    # Ekran sınırları
    x = max(0, min(600, x))
    y = max(0, min(600, y))

    # Arı çizimi
    scale = 0.6 + z / 100.0
    scale = max(0.3, min(scale, 1.7))
    scaled_bee = pygame.transform.scale(bee_img_original, (int(60 * scale), int(60 * scale)))
    rotated_bee = pygame.transform.rotate(scaled_bee, bee_angle)
    bee_rect = rotated_bee.get_rect(center=(x, y))
    screen.blit(rotated_bee, bee_rect)


    draw_large_bee()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
