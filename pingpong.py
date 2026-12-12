##modul
import pygame
import random
pygame.init()

##variabel
lebar_scene = 300
tinggi_scene = 300
judul_scene = 'PERMAINAN PING PONG'
warna_belakang = (85, 154, 235)
gambar_belakang = "mejaPingpong.png"
gambar_papan = "raket.png"
gambar_bola = "bola.png"
lagu_belakang = "musik.mp3"
GAME_RUN = True
GAME_FINISH = False

##variabel poin
skor_kiri = 0
skor_kanan = 0
skor_menang = 5          # siapa yang duluan dapat 5 poin, dia menang
pemenang = ""
bola_speed_x = 3         # arah gerak bola ke kanan/kiri
bola_speed_y = 3         # arah gerak bola ke atas/bawah
ai_speed = 1             # kecepatan papan AI (makin besar makin susah dikalahkan)
ai_meleset = 70          # seberapa sering AI salah tebak (makin besar makin mudah dikalahkan)
ai_salah = 0             # kesalahan tebakan AI di rally ini

##variabel waktu
waktu_main = 30          # lama permainan dalam detik
sisa_waktu = waktu_main

##scene
scene = pygame.display.set_mode((lebar_scene, tinggi_scene))
pygame.display.set_caption(judul_scene)
fps = pygame.time.Clock()
scene.fill(warna_belakang)
belakang = pygame.transform.scale(pygame.image.load(gambar_belakang).convert_alpha(),
            (lebar_scene, tinggi_scene))

##musik
pygame.mixer.init()
pygame.mixer.music.load(lagu_belakang)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play()


##tulisan
pygame.font.init()
font_skor = pygame.font.Font(None, 32)
font_menang = pygame.font.Font(None, 30)
font_kecil = pygame.font.Font(None, 20)
warna_tulisan = (255, 255, 255)
warna_menang = (255, 215, 0)


##class
class GameSprite(pygame.sprite.Sprite):
    def __init__(self, gambar, x, y, speed, lebar, tinggi):
        super().__init__()
        self.tinggi = tinggi
        self.lebar = lebar
        # convert_alpha() supaya bagian transparan PNG tetap transparan (tidak jadi kotak/bayangan)
        self.image = pygame.transform.scale(pygame.image.load(gambar).convert_alpha(),
                        (self.lebar, self.tinggi))
        self.speed = speed
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    def tampil(self):
        scene.blit(self.image, (self.rect.x, self.rect.y))

##sprite
papan_kiri = GameSprite(gambar_papan, 10, 10, 3, 30, 100)
papan_kanan = GameSprite(gambar_papan, lebar_scene-50, 10, 3, 30, 100)
bola = GameSprite(gambar_bola, lebar_scene/2-50, tinggi_scene/2-50, 3, 50, 50)

##fungsi
def reset_bola():
    # bola kembali ke tengah dan arahnya dibalik
    global bola_speed_x
    bola.rect.center = (lebar_scene // 2, tinggi_scene // 2)
    bola_speed_x = -bola_speed_x

def hitung_pantulan(papan):
    # kena ujung papan -> bola miring tajam, kena tengah -> bola lebih datar
    jarak = bola.rect.centery - papan.rect.centery
    speed_y = jarak // 12
    if speed_y == 0:
        speed_y = 1 if jarak >= 0 else -1
    return max(-5, min(5, speed_y))

##game loop
waktu_mulai = pygame.time.get_ticks()   # catat waktu mulai (milidetik)
while GAME_RUN:
    ## bagian event handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            GAME_RUN = False
        # tekan R untuk main lagi setelah ada pemenang
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r and GAME_FINISH:
            skor_kiri = 0
            skor_kanan = 0
            pemenang = ""
            reset_bola()
            waktu_mulai = pygame.time.get_ticks()   # timer mulai lagi dari awal
            GAME_FINISH = False

    ##game over
    if GAME_FINISH == False:
        ##gerak papan AI (kiri): mengikuti bola
        if bola_speed_x < 0:
            target_y = bola.rect.centery + ai_salah   # bola datang -> kejar bola (kadang salah tebak)
        else:
            target_y = tinggi_scene // 2          # bola menjauh -> kembali ke tengah
        if papan_kiri.rect.centery < target_y - 10 and papan_kiri.rect.bottom < tinggi_scene:
            papan_kiri.rect.y += ai_speed
        if papan_kiri.rect.centery > target_y + 10 and papan_kiri.rect.top > 0:
            papan_kiri.rect.y -= ai_speed

        ##gerak papan pemain (kanan): panah atas/bawah
        tombol = pygame.key.get_pressed()
        if tombol[pygame.K_UP] and papan_kanan.rect.top > 0:
            papan_kanan.rect.y -= papan_kanan.speed
        if tombol[pygame.K_DOWN] and papan_kanan.rect.bottom < tinggi_scene:
            papan_kanan.rect.y += papan_kanan.speed

        ##gerak bola
        bola.rect.x += bola_speed_x
        bola.rect.y += bola_speed_y

        # mantul di atas dan bawah
        if bola.rect.top <= 0:
            bola_speed_y = abs(bola_speed_y)
        if bola.rect.bottom >= tinggi_scene:
            bola_speed_y = -abs(bola_speed_y)

        # mantul kena papan, bola didorong keluar supaya tidak menumpuk/menempel di papan
        if pygame.sprite.collide_rect(bola, papan_kiri):
            bola_speed_x = abs(bola_speed_x)
            bola.rect.left = papan_kiri.rect.right
            bola_speed_y = hitung_pantulan(papan_kiri)
        if pygame.sprite.collide_rect(bola, papan_kanan):
            bola_speed_x = -abs(bola_speed_x)
            bola.rect.right = papan_kanan.rect.left
            bola_speed_y = hitung_pantulan(papan_kanan)
            ai_salah = random.randint(-ai_meleset, ai_meleset)   # AI menebak arah bola

        ##poin
        if bola.rect.left <= 0:              # lewat sisi kiri -> poin kanan
            skor_kanan += 1
            reset_bola()
        if bola.rect.right >= lebar_scene:   # lewat sisi kanan -> poin kiri
            skor_kiri += 1
            reset_bola()

        ##cek pemenang
        if skor_kiri >= skor_menang:
            pemenang = "KOMPUTER MENANG!"
            GAME_FINISH = True
        if skor_kanan >= skor_menang:
            pemenang = "KAMU MENANG!"
            GAME_FINISH = True

        ##cek waktu: kalau waktu habis, poin terbanyak menang
        sisa_waktu = waktu_main - (pygame.time.get_ticks() - waktu_mulai) // 1000
        if sisa_waktu <= 0 and GAME_FINISH == False:
            sisa_waktu = 0
            if skor_kiri > skor_kanan:
                pemenang = "KOMPUTER MENANG!"
            elif skor_kanan > skor_kiri:
                pemenang = "KAMU MENANG!"
            else:
                pemenang = "SERI!"
            GAME_FINISH = True

        ##tampil dan jalan
        scene.fill(warna_belakang)        # hapus frame lama dengan warna biru
        scene.blit(belakang, (0, 0))
        papan_kanan.tampil()
        papan_kiri.tampil()
        bola.tampil()

        ##tampil skor
        teks_skor = font_skor.render(str(skor_kiri) + " : " + str(skor_kanan), True, warna_tulisan)
        scene.blit(teks_skor, (lebar_scene / 2 - teks_skor.get_width() / 2, 10))

        ##tampil waktu
        teks_waktu = font_kecil.render("Waktu: " + str(sisa_waktu), True, warna_tulisan)
        scene.blit(teks_waktu, (lebar_scene / 2 - teks_waktu.get_width() / 2, 35))

    else:
        ##tampil pemenang
        scene.fill(warna_belakang)        # hapus frame lama dengan warna biru
        scene.blit(belakang, (0, 0))
        teks_skor = font_skor.render(str(skor_kiri) + " : " + str(skor_kanan), True, warna_tulisan)
        teks_menang = font_menang.render(pemenang, True, warna_menang)
        teks_ulang = font_kecil.render("Tekan R untuk main lagi", True, warna_tulisan)
        scene.blit(teks_skor, (lebar_scene / 2 - teks_skor.get_width() / 2, 100))
        scene.blit(teks_menang, (lebar_scene / 2 - teks_menang.get_width() / 2, 140))
        scene.blit(teks_ulang, (lebar_scene / 2 - teks_ulang.get_width() / 2, 180))

    ##bagian penting
    fps.tick(60)
    pygame.display.update()
