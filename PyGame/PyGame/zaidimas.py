import pygame
import sys
import os

# Langas ir žaidimo nustatymai
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 720
FPS = 40
ANIMATION_SPEED = 4  # Kas kelintas kadras keičiasi vaizdas (animacija)

# Spalvos
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)

'''
===================================
KLASĖS
===================================
'''

class Player(pygame.sprite.Sprite):
    """
    Žaidėjo veikėjas (robotas) su animacija ir judėjimu
    """
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        # Įkeliame roboto paveikslėlius (kadrus animacijai)
        self.images_right = []
        self.images_left = []
        
        for i in range(1, 5):
            # Paveikslėliai kai robotas žiūri į dešinę
            img = pygame.image.load(os.path.join('Images', f'robot{i}.png')).convert_alpha()
            self.images_right.append(img)
            # Apversti paveikslėliai, kai žiūri į kairę
            img_flipped = pygame.transform.flip(img, True, False)
            self.images_left.append(img_flipped)
        
        # Pradinė būsena
        self.image = self.images_right[0]
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = WINDOW_HEIGHT - 250  # Padedame ant „žemės“
        
        # Animacijos duomenys
        self.frame = 0
        self.counter = 0
        
        # Judėjimo duomenys
        self.movex = 0
        self.facing_right = True
    
    def update(self):
        """
        Atnaujina žaidėjo vietą ir animaciją
        """
        # Judėjimas horizontaliai
        self.rect.x += self.movex
        
        # Neleidžia išeiti iš ekrano ribų
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WINDOW_WIDTH:
            self.rect.right = WINDOW_WIDTH
        
        # Judėjimo animacija
        if self.movex != 0:
            self.counter += 1
            if self.counter >= ANIMATION_SPEED:
                self.counter = 0
                self.frame = (self.frame + 1) % 4
                
                # Pasirenkame teisingą pusę pagal kryptį
                if self.facing_right:
                    self.image = self.images_right[self.frame]
                else:
                    self.image = self.images_left[self.frame]
        else:
            # Kai stovi, rodomas pirmas kadras
            self.frame = 0
            if self.facing_right:
                self.image = self.images_right[0]
            else:
                self.image = self.images_left[0]
    
    def control(self, x):
        """
        Valdo žaidėjo judėjimą (pagal paspaustą klavišą)
        """
        self.movex = x
        
        # Nustato į kurią pusę žiūrėti
        if x > 0:
            self.facing_right = True
        elif x < 0:
            self.facing_right = False


class Drone(pygame.sprite.Sprite):
    """
    Dronas, kuris juda pats pirmyn ir atgal
    """
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        
        # Įkeliame drono paveikslėlius animacijai
        self.images = []
        for i in range(1, 3):
            img = pygame.image.load(os.path.join('Images', f'drone{i}.png')).convert_alpha()
            self.images.append(img)
        
        # Pradinė būsena
        self.image = self.images[0]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Animacijos duomenys
        self.frame = 0
        self.counter = 0
        
        # Judėjimo duomenys
        self.move_speed = 3
        self.direction = 1  # 1 = į dešinę, -1 = į kairę
        self.min_x = 50
        self.max_x = WINDOW_WIDTH - 250
    
    def update(self):
        """
        Atnaujina drono vietą ir animaciją
        """
        # Dronas juda automatiškai
        self.rect.x += self.move_speed * self.direction
        
        # Kai pasiekia kraštą, apsisuka
        if self.rect.x <= self.min_x:
            self.direction = 1
        elif self.rect.x >= self.max_x:
            self.direction = -1
        
        # Keičiami paveikslėliai (animacija)
        self.counter += 1
        if self.counter >= ANIMATION_SPEED:
            self.counter = 0
            self.frame = (self.frame + 1) % 2
            self.image = self.images[self.frame]


'''
===================================
PARUOŠIMAS
===================================
'''

# Įjungiam Pygame
pygame.init()

# Sukuriam langą
window = pygame.display.set_mode([WINDOW_WIDTH, WINDOW_HEIGHT])
pygame.display.set_caption("CYBER RUNNER")

# Laikrodis (kontroliuoja FPS)
clock = pygame.time.Clock()

# Įkeliame fono paveikslėlį
background = pygame.image.load(os.path.join('Images', 'background.png')).convert()

# Sukuriame šriftus tekstui
font_large = pygame.font.Font(None, 80)
font_small = pygame.font.Font(None, 40)

# Sukuriam žaidėjo objektą
player = Player()
player_group = pygame.sprite.Group()
player_group.add(player)

# Sukuriam drono objektą
drone = Drone(400, 150)
drone_group = pygame.sprite.Group()
drone_group.add(drone)

'''
===================================
PAGRINDINIS CIKLAS
===================================
'''

main_loop = True

while main_loop:
    # Tikriname visus įvykius (klavišai, uždarymas ir t.t.)
    for event in pygame.event.get():
        # Jei uždarom langą – baigiam žaidimą
        if event.type == pygame.QUIT:
            pygame.quit()
            try:
                sys.exit()
            finally:
                main_loop = False
        
        # Kai paspaudžiam klavišą
        if event.type == pygame.KEYDOWN:
            # ESC arba Q – išeiti iš žaidimo
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                pygame.quit()
                try:
                    sys.exit()
                finally:
                    main_loop = False
            
            # Kairė rodyklė – eiti į kairę
            if event.key == pygame.K_LEFT:
                player.control(-5)
            
            # Dešinė rodyklė – eiti į dešinę
            if event.key == pygame.K_RIGHT:
                player.control(5)
        
        # Kai atleidžiam klavišą – sustojam
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                player.control(0)
    
    # Atnaujinam visus veikėjus
    player_group.update()
    drone_group.update()
    
    # Nupiešiam foną
    window.blit(background, (0, 0))
    
    # Žaidimo pavadinimas viršuje
    title_text = font_large.render("CYBER RUNNER", True, CYAN)
    title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 40))
    
    # Šešėlis (kad tekstas atrodytų ryškesnis)
    for offset in [(2, 2), (-2, 2), (2, -2), (-2, -2)]:
        shadow_rect = title_rect.copy()
        shadow_rect.x += offset[0]
        shadow_rect.y += offset[1]
        shadow_text = font_large.render("CYBER RUNNER", True, (0, 100, 100))
        window.blit(shadow_text, shadow_rect)
    
    window.blit(title_text, title_rect)
    
    # Parodomos valdymo instrukcijos
    instructions = font_small.render("Rodykles: <- -> | Iseiti: ESC", True, WHITE)
    window.blit(instructions, (WINDOW_WIDTH // 2 - 200, 90))
    
    # Nupiešiam droną
    drone_group.draw(window)
    
    # Nupiešiam žaidėją
    player_group.draw(window)
    
    # Atnaujinam ekraną
    pygame.display.flip()
    
    # Ribojam FPS (kiek kartų per sekundę atsinaujina ekranas)
    clock.tick(FPS)
