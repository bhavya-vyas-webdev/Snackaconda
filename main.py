import os
import asyncio
import pygame as pg
from random import randrange

pg.init()

# Background Music
pg.mixer.init()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
music_path = os.path.join(BASE_DIR, "Peachtea - Somewhere in the Elevator.ogg")
pg.mixer.music.load(music_path)
pg.mixer.music.set_volume(0.4)
pg.mixer.music.play(-1)
pg.mixer.music.pause()

# Bite Sound
bite_path = os.path.join(BASE_DIR, "apple_bite.ogg")
bite_sound = pg.mixer.Sound(bite_path)
bite_sound.set_volume(0.8)  # Keep over background music

# Swish Sound
swish_path = os.path.join(BASE_DIR, "foom_0.ogg")
swish_sound = pg.mixer.Sound(swish_path)
swish_sound.set_volume(0.8)  # Keep over background music

WIDTH, HEIGHT = 960, 540
screen = pg.display.set_mode((WIDTH, HEIGHT))
TILE_SIZE = HEIGHT // 20
COLS = WIDTH // TILE_SIZE
ROWS = HEIGHT // TILE_SIZE
MAX_X = (COLS - 1) * TILE_SIZE + TILE_SIZE // 2
MAX_Y = (ROWS - 1) * TILE_SIZE + TILE_SIZE // 2
get_random_position = lambda: [randrange(0, COLS) * TILE_SIZE + TILE_SIZE // 2, randrange(0, ROWS) * TILE_SIZE + TILE_SIZE // 2]
snake = pg.rect.Rect([0, 0, TILE_SIZE - 2, TILE_SIZE - 2])
snake.center = get_random_position()
length = 1
segments = [snake.copy()]
snake_dir = (0, 0)
time, time_step = 0, 110
food = snake.copy()
food.center = get_random_position()
clock = pg.time.Clock()
dirs = {pg.K_UP: 1, pg.K_DOWN: 1, pg.K_LEFT: 1, pg.K_RIGHT: 1}
score = 0

# Fonts
font_large = pg.font.SysFont('arial', 60)
font_medium = pg.font.SysFont('arial', 30)
font_small = pg.font.SysFont('arial', 22)

# Highscore Files
HIGHSCORE_FILE = "highscore.txt"

def load_high_score():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, 'r') as f:
                return int(f.read().strip())
        except (ValueError):
            return 0
    return 0

def save_high_score(new_high_score):
        with open(HIGHSCORE_FILE, 'w') as f:
            f.write(str(new_high_score))


#Reset Game
def reset_game():
    snake.center = get_random_position()
    food.center = get_random_position()
    pg.mixer.music.unpause()
    return (
        1,                                                          # length
        [snake.copy()],                                             # segments
        (0, 0),                                                     # snake_dir
        {pg.K_UP: 1, pg.K_DOWN: 1, pg.K_LEFT: 1, pg.K_RIGHT: 1},    # dirs
        0,                                                          # score
        "Playing",                                                  # game_state
    )



async def main():
    high_score = load_high_score()
    time, time_step = 0, 140
    length, segments, snake_dir, dirs, score, game_state = reset_game()
    game_state = "Welcome"    

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    pg.quit()
                    return
                if game_state in ("Welcome", "Game Over"):
                    if event.key == pg.K_SPACE:
                        length, segments, snake_dir, dirs, score, game_state = reset_game()
                    if event.key == pg.K_TAB:
                        game_state = "Welcome"
                elif game_state in ("Playing"):
                    if event.key == pg.K_f:
                        swish_sound.play()
                    if event.key == pg.K_UP and dirs[pg.K_UP]:
                        snake_dir = (0, -TILE_SIZE)
                        dirs = {pg.K_UP: 1, pg.K_DOWN: 0, pg.K_LEFT: 1, pg.K_RIGHT: 1}
                    elif event.key == pg.K_DOWN and dirs[pg.K_DOWN]:
                        snake_dir = (0, TILE_SIZE)
                        dirs = {pg.K_UP: 0, pg.K_DOWN: 1, pg.K_LEFT: 1, pg.K_RIGHT: 1}
                    elif event.key == pg.K_LEFT and dirs[pg.K_LEFT]:
                        snake_dir = (-TILE_SIZE, 0)
                        dirs = {pg.K_UP: 1, pg.K_DOWN: 1, pg.K_LEFT: 1, pg.K_RIGHT: 0}
                    elif event.key == pg.K_RIGHT and dirs[pg.K_RIGHT]:
                        snake_dir = (TILE_SIZE, 0)
                        dirs = {pg.K_UP: 1, pg.K_DOWN: 1, pg.K_LEFT: 0, pg.K_RIGHT: 1}
        screen.fill('black')

        if game_state == ("Welcome"):
            title_word = "Snackaconda!"
            letter_colors = {
                's': 'green',
                'o': 'yellow',
                'a': 'red'
            }

            # 1. Render
            rendered_letters = []
            for char in title_word:
                # Look up color by lowercase letter; default to 'white' for all other letters
                color = letter_colors.get(char.lower(), 'white')
                
                main_surf = font_large.render(char, True, color)
                shadow_surf = font_large.render(char, True, 'gray20')
                rendered_letters.append((main_surf, shadow_surf))

            # 2. Center
            total_width = sum(main.get_width() for main, _ in rendered_letters)
            current_x = WIDTH // 2 - total_width // 2
            title_y = HEIGHT // 2 - font_large.get_height() // 2 - 100

            # 3. Blit
            for main_surf, shadow_surf in rendered_letters:
                screen.blit(shadow_surf, (current_x + 5, title_y + 5))
                screen.blit(main_surf, (current_x, title_y))
                current_x += main_surf.get_width()

            high_score_text = font_medium.render(f"High Score: {high_score}", True, 'white')
            screen.blit(high_score_text, (WIDTH // 2 - high_score_text.get_width() // 2, title_y + 100))

            arrow_text = font_small.render('Use Arrow Keys to move and eat the red food', True, 'white')
            screen.blit(arrow_text, (WIDTH // 2 - arrow_text.get_width() // 2, title_y + 160))

            speed_boost_text = font_small.render('Hold F to quadruple your speed while quadrupling your points per food eaten and length', True, 'white')
            screen.blit(speed_boost_text, (WIDTH // 2 - speed_boost_text.get_width() // 2, title_y + 200))

            warning_text = font_small.render('Make sure to avoid your own tail!', True, 'white')
            screen.blit(warning_text, (WIDTH // 2 - warning_text.get_width() // 2, title_y + 240))

            start_text = font_small.render("Press SPACE to start", True, 'white')
            screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, title_y + 290))

            quit_text = font_small.render("Press ESC to quit", True, 'white')
            screen.blit(quit_text, (WIDTH // 2 - quit_text.get_width() // 2, title_y + 330))

        elif game_state == "Playing":
            # Check selfeating
            self_eating = pg.Rect.collidelist(snake, segments[:-1]) != -1
            if self_eating:
                game_state = "Game Over"
                pg.mixer.music.pause()


            # Speed Boost
            keys = pg.key.get_pressed()
            is_boosting = keys[pg.K_f]

            
            if is_boosting == True:
                time_step = 35
                snake_drawing = [pg.draw.rect(screen, 'yellow', segment) for segment in segments]
                if snake.colliderect(food):
                    food.center = get_random_position()
                    length += 4
                    score += 4
                    if score > high_score:
                        high_score = score
                        save_high_score(high_score)
                    bite_sound.play()
                
            if is_boosting == False:
                time_step = 140
                snake_drawing = [pg.draw.rect(screen, 'green', segment) for segment in segments]
                if snake.colliderect(food):
                    food.center = get_random_position()
                    length += 1
                    score += 1
                    if score > high_score:
                        high_score = score
                        save_high_score(high_score)
                    bite_sound.play()


            # Draw food
            pg.draw.rect(screen, 'red', food)

            #score
            live_score = font_small.render(f"Score: {score} High Score: {high_score}", True, 'white')
            screen.blit(live_score, (20, 20))

            # Move snake
            time_now = pg.time.get_ticks()
            if time_now - time > time_step:
                time = time_now
                snake.move_ip(snake_dir)

                # Wrap around screen
                if snake.centerx < 0:
                    snake.centerx = MAX_X
                if snake.centerx > MAX_X:
                    snake.centerx = TILE_SIZE // 2
                if snake.centery < 0:
                    snake.centery = MAX_Y
                if snake.centery > MAX_Y:
                    snake.centery = TILE_SIZE // 2

                segments.append(snake.copy())
                segments = segments[-length:]


        elif game_state == "Game Over":
            # Game Over Screen
            game_over_text = font_large.render("Snack Over!", True, 'white')
            final_score = font_medium.render(f"Final Score: {score}", True, 'white')
            restart_text = font_small.render("Press SPACE to restart", True, 'white')
            main_menu_text = font_small.render("Press TAB for main menu", True, 'white')
            exit_text = font_small.render("Press ESC to exit", True, 'white')
            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - game_over_text.get_height() // 2))
            screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + game_over_text.get_height() // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + game_over_text.get_height() // 2 + 70))
            screen.blit(main_menu_text, (WIDTH // 2 - main_menu_text.get_width() // 2, HEIGHT // 2 + game_over_text.get_height() // 2 + 100))
            screen.blit(exit_text, (WIDTH // 2 - exit_text.get_width() // 2, HEIGHT // 2 + game_over_text.get_height() // 2 + 130))
            
        pg.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

asyncio.run(main())