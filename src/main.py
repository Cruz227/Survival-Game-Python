import pygame
import sys
import random
from settings import *
from sprites import Player, SkeletonEnemy, Arrow, DroppedArrow, Particle, FloatingText, QuiverUpgrade
from background import ParallaxBackground, Ground
from ui import Button
from game_functions import draw_text

pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Archery Shooting Game")
clock = pygame.time.Clock()

def main_menu():
    start_btn = Button(WIDTH // 2, HEIGHT // 2 - 50, "start_btn.png", 0.8, center=True)
    exit_btn = Button(WIDTH // 2, HEIGHT // 2 + 50, "exit_btn.png", 0.8, center=True)
    
    parallax = ParallaxBackground(WIDTH, HEIGHT) 
    
    run = True
    while run:
        clock.tick(FPS)
        screen.fill(BLACK)
        
        parallax.draw(screen)
        draw_text(screen, "ARCHER'S ADVENTURES", 48, WIDTH // 2, HEIGHT // 4)
        
        if start_btn.draw(screen):
            game_loop() 
        if exit_btn.draw(screen):
            run = False
            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
        
        pygame.display.update()

    pygame.quit()
    sys.exit()

def game_loop():
    display_surface = pygame.Surface((WIDTH, HEIGHT))
    parallax = ParallaxBackground(WIDTH, HEIGHT)
    
    all_sprites = pygame.sprite.Group()
    platforms = pygame.sprite.Group()
    mobs = pygame.sprite.Group()
    arrows = pygame.sprite.Group()
    dropped_arrows = pygame.sprite.Group()
    upgrades = pygame.sprite.Group()
    particles = pygame.sprite.Group()
    floating_texts = pygame.sprite.Group()
    
    intro_msg_timer = 200
    
    last_enemy_spawn = pygame.time.get_ticks()
    enemy_frequency = 3000 

    player = Player()
    all_sprites.add(player)
    
    temp_ground = Ground(0, 0)
    ground_width = temp_ground.rect.width
    ground_height = temp_ground.rect.height
    floor_y = HEIGHT - 50 

    for i in range(int(WIDTH / ground_width) + 2):
        g = Ground(i * ground_width, floor_y)
        all_sprites.add(g)
        platforms.add(g)

    enemies_defeated = 0
    start_time = pygame.time.get_ticks()
    running = True
    paused = False 
    is_dead = False
    death_timer = 0
    
    level = 1
    level_up_timer = 0
    
    shake_time = 0
    combo_count = 0
    last_combo_time = 0
    
    world_offset = 0
    max_scroll_left = -WIDTH * 2
    max_scroll_right = WIDTH * 2
    
    while running:
        clock.tick(FPS)
        now = pygame.time.get_ticks()

        if is_dead:
            if now - death_timer > 2000:
                survival_time = (death_timer - start_time) // 1000
                game_over_screen(enemies_defeated, survival_time)
                running = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p: 
                    paused = not paused
                    
                if not paused and not is_dead: 
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        player.rect.y += 2
                        hits = pygame.sprite.spritecollide(player, platforms, False)
                        player.rect.y -= 2
                        if hits:
                            player.jump()
                    
                    if event.key == pygame.K_v:
                        arrow = player.shoot()
                        if arrow:
                            all_sprites.add(arrow)
                            arrows.add(arrow)
                
                if event.key == pygame.K_ESCAPE:
                    running = False 

        if paused:
            draw_text(screen, "PAUSED", 48, WIDTH / 2, HEIGHT / 2)
            pygame.display.flip()
            continue

        if not is_dead:
            new_level = (enemies_defeated // 10) + 1
            if new_level > level:
                level = new_level
                enemy_frequency = max(500, enemy_frequency - 400)
                level_up_timer = 255

            player.update()
            
            scroll_x = 0
            if player.rect.centerx > WIDTH * 0.6 and player.speedx > 0:
                scroll_x = player.speedx
            elif player.rect.centerx < WIDTH * 0.4 and player.speedx < 0:
                scroll_x = player.speedx

            if scroll_x > 0 and world_offset + scroll_x > max_scroll_right:
                scroll_x = max_scroll_right - world_offset
            elif scroll_x < 0 and world_offset + scroll_x < max_scroll_left:
                scroll_x = max_scroll_left - world_offset
                
            world_offset += scroll_x
            player.rect.x -= scroll_x

            if player.rect.left < 0:
                player.rect.left = 0
            if player.rect.right > WIDTH:
                player.rect.right = WIDTH

            parallax.update(-scroll_x * 0.5)

            for sprite in all_sprites:
                if sprite != player:
                    sprite.rect.x -= scroll_x

            arrows.update()
            dropped_arrows.update(platforms)
            upgrades.update(platforms)
            particles.update()
            floating_texts.update()
            mobs.update(player.rect.center)
            platforms.update(0)
            
            if intro_msg_timer > 0:
                intro_msg_timer -= 1
            
            for arrow in arrows:
                if arrow.rect.right < 0 or arrow.rect.left > WIDTH:
                    da = DroppedArrow(arrow.rect.centerx, floor_y - 20)
                    if arrow.rect.right < 0: da.rect.left = 10
                    if arrow.rect.left > WIDTH: da.rect.right = WIDTH - 20
                    all_sprites.add(da)
                    dropped_arrows.add(da)
                    arrow.kill()
                    
            pickup_hits = pygame.sprite.spritecollide(player, dropped_arrows, False)
            for hit in pickup_hits:
                if player.arrows < player.max_arrows:
                    player.add_arrow()
                    hit.kill()
                
            pickup_upgrades = pygame.sprite.spritecollide(player, upgrades, True)
            for hit in pickup_upgrades:
                player.max_arrows += 1
                ft = FloatingText(player.rect.centerx, player.rect.top - 20, "+1 FLECHA MAX!", GREEN)
                all_sprites.add(ft)
                floating_texts.add(ft)
            
            if player.speedy > 0: 
                hits = pygame.sprite.spritecollide(player, platforms, False)
                if hits:
                    lowest = hits[0]
                    for hit in hits:
                        if hit.rect.top > lowest.rect.top:
                            lowest = hit
       
                    if player.rect.bottom < lowest.rect.bottom: 
                        player.rect.bottom = lowest.rect.top + 62.35
                        player.speedy = 0

            if now - last_enemy_spawn > enemy_frequency:
                 last_enemy_spawn = now
                 side = random.choice(["left", "right"])
                 is_red = random.random() < 0.15
                 if side == "left":
                     e = SkeletonEnemy(-50, floor_y - 10, is_red=is_red)
                 else:
                     e = SkeletonEnemy(WIDTH + 50, floor_y - 10, is_red=is_red)
                 all_sprites.add(e)
                 mobs.add(e)

            for mob in mobs:
                if mob.state != 'dead':
                    mob_hits = pygame.sprite.spritecollide(mob, platforms, False)
                    if mob_hits:
                        mob.rect.bottom = mob_hits[0].rect.top
                        mob.vy = 0

            arrow_hits = pygame.sprite.groupcollide(mobs, arrows, False, False)
            for mob, hit_arrows in arrow_hits.items():
                if mob.state != 'dead':
                    for arr in hit_arrows:
                        arr.kill()

                    mob.die()
                    enemies_defeated += 1
                    
                    if mob.is_red:
                        da1 = DroppedArrow(mob.rect.centerx - 15, mob.rect.centery)
                        da2 = DroppedArrow(mob.rect.centerx + 15, mob.rect.centery)
                        all_sprites.add(da1, da2)
                        dropped_arrows.add(da1, da2)
                        ft = FloatingText(mob.rect.centerx, mob.rect.top - 20, "+1 FLECHA EXTRA", RED)
                        all_sprites.add(ft)
                        floating_texts.add(ft)
                    elif random.random() < 0.15: 
                        qu = QuiverUpgrade(mob.rect.centerx, mob.rect.centery)
                        all_sprites.add(qu)
                        upgrades.add(qu)
                        da = DroppedArrow(mob.rect.centerx, mob.rect.centery)
                        all_sprites.add(da)
                        dropped_arrows.add(da)
                    else:
                        da = DroppedArrow(mob.rect.centerx, mob.rect.centery)
                        all_sprites.add(da)
                        dropped_arrows.add(da)
                    
                    for _ in range(6):
                        p = Particle(mob.rect.centerx, mob.rect.centery)
                        all_sprites.add(p)
                        particles.add(p)
                        
                    if now - last_combo_time < 2500:
                        combo_count += 1
                    else:
                        combo_count = 1
                    last_combo_time = now
                    
                    if combo_count > 1:
                        ft = FloatingText(mob.rect.centerx, mob.rect.top - 20, f"x{combo_count} Combo!")
                        all_sprites.add(ft)
                        floating_texts.add(ft)
                        
                    shake_time = 10

            mob_hits = pygame.sprite.spritecollide(player, mobs, False, pygame.sprite.collide_mask)
            if mob_hits:
                for mob in mob_hits:
                    if mob.state == 'dead': continue
                    visual_feet_y = player.rect.bottom - 62
                    if player.speedy > 0 and mob.rect.top - 15 < visual_feet_y < mob.rect.centery:
                        mob.die()
                        player.speedy = -12 
                        enemies_defeated += 1
                        if mob.is_red:
                            da1 = DroppedArrow(mob.rect.centerx, mob.rect.centery)
                            all_sprites.add(da1)
                            dropped_arrows.add(da1)
                            ft = FloatingText(mob.rect.centerx, mob.rect.top - 20, "+1 FLECHA EXTRA", RED)
                            all_sprites.add(ft)
                            floating_texts.add(ft)
                        elif random.random() < 0.15: 
                            qu = QuiverUpgrade(mob.rect.centerx, mob.rect.centery)
                            all_sprites.add(qu)
                            upgrades.add(qu)

                        for _ in range(6):
                            p = Particle(mob.rect.centerx, mob.rect.centery)
                            all_sprites.add(p)
                            particles.add(p)
                            
                        if now - last_combo_time < 2500:
                            combo_count += 1
                        else:
                            combo_count = 1
                        last_combo_time = now
                        
                        if combo_count > 1:
                            ft = FloatingText(mob.rect.centerx, mob.rect.top - 20, f"x{combo_count} Combo!")
                            all_sprites.add(ft)
                            floating_texts.add(ft)
                            
                        shake_time = 15
                    elif visual_feet_y > mob.rect.top - 10:
                        if not player.invincible and player.health > 0:
                            damage = 20 if mob.is_red else 10
                            player.take_damage(damage)
                            if player.health <= 0:
                                is_dead = True
                                death_timer = now
                                player.die()

            if player.rect.top > HEIGHT:
                is_dead = True
                death_timer = now
                player.die()
        else:
            player.update()
            
        right_most = -9999
        left_most = 9999
        for plat in platforms:
            if plat.rect.right > right_most:
                right_most = plat.rect.right
            if plat.rect.left < left_most:
                left_most = plat.rect.left
        
        while right_most < WIDTH + ground_width:
            g = Ground(right_most, floor_y)
            all_sprites.add(g)
            platforms.add(g)
            right_most += ground_width

        while left_most > -ground_width:
            g = Ground(left_most - ground_width, floor_y)
            all_sprites.add(g)
            platforms.add(g)
            left_most -= ground_width

        for plat in platforms:
            if plat.rect.right < -ground_width * 2 or plat.rect.left > WIDTH + ground_width * 2:
                plat.kill()

        display_surface.fill(BLACK)
        parallax.draw(display_surface)
        all_sprites.draw(display_surface)
        
        if player.health > 0:
            bar_width = 40
            bar_height = 5
            health_ratio = player.health / player.max_health
            x = player.rect.centerx - (bar_width // 2)
            y = player.rect.top + 35
            pygame.draw.rect(display_surface, RED, (x, y, bar_width, bar_height))
            pygame.draw.rect(display_surface, GREEN, (x, y, bar_width * health_ratio, bar_height))
        
        draw_text(display_surface, f"Kills: {enemies_defeated}", 22, WIDTH / 2, 10)
        draw_text(display_surface, f"Level: {level}", 18, WIDTH - 60, 10)
        draw_text(display_surface, f"Arrows: {player.arrows}/{player.max_arrows}", 22, WIDTH / 2, 40)
        
        if intro_msg_timer > 0:
            alpha = min(255, intro_msg_timer * 2)
            font_name = pygame.font.match_font('arial')
            font1 = pygame.font.Font(font_name, 22)
            text_surf1 = font1.render("Recuerda noble heroe, tus flechas no son infinitas", True, WHITE)
            text_surf2 = font1.render("como no lo es la maldad. Recogelas y vence.", True, WHITE)
            text_surf1.set_alpha(alpha)
            text_surf2.set_alpha(alpha)
            r1 = text_surf1.get_rect(center=(WIDTH / 2, HEIGHT / 3))
            r2 = text_surf2.get_rect(center=(WIDTH / 2, HEIGHT / 3 + 25))
            display_surface.blit(text_surf1, r1)
            display_surface.blit(text_surf2, r2)
        
        instructions = [
            "CONTROLS:",
            "Arrows: Move",
            "Space: Jump",
            "V: Shoot",
            "P: Pause"
        ]
        
        for i, line in enumerate(instructions):
            draw_text(display_surface, line, 14, 65, 10 + (i * 15), WHITE) 

        if level_up_timer > 0:
            font_name = pygame.font.match_font('arial')
            font_val = pygame.font.Font(font_name, 64)
            text_surf = font_val.render(f"NIVEL {level}", True, GOLD)
            text_surf.set_alpha(level_up_timer)
            r = text_surf.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 50))
            display_surface.blit(text_surf, r)
            level_up_timer = max(0, level_up_timer - 5)

        shake_offset_x = 0
        shake_offset_y = 0
        if shake_time > 0:
            shake_time -= 1
            shake_offset_x = random.randint(-4, 4)
            shake_offset_y = random.randint(-4, 4)
            
        screen.fill(BLACK)
        screen.blit(display_surface, (shake_offset_x, shake_offset_y))
        pygame.display.flip()

def game_over_screen(kills, time):
    screen.fill(BLACK)
    draw_text(screen, "GAME OVER", 64, WIDTH / 2, HEIGHT / 4, RED)
    draw_text(screen, f"Enemies Defeated: {kills}", 32, WIDTH / 2, HEIGHT / 2)
    draw_text(screen, f"Game Time: {time}s", 22, WIDTH / 2, HEIGHT / 2 + 50)
    draw_text(screen, "Press any key to return to menu", 18, WIDTH // 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP:
                waiting = False

if __name__ == "__main__":
    main_menu()
