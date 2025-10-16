import pygame
from .paddle import Paddle
from .ball import Ball

# Game Engine

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        self.game_over = False
        self.winner = ""
        self.winning_score = 5

        # --- ADD THESE LINES TO LOAD SOUNDS ---
        try:
            self.paddle_hit_sound = pygame.mixer.Sound("assets/paddle_hit.wav")
            self.wall_bounce_sound = pygame.mixer.Sound("assets/wall_bounce.wav")
            self.score_sound = pygame.mixer.Sound("assets/score.wav")
        except pygame.error as e:
            print(f"Error loading sound file: {e}")
            print("Please ensure 'assets' folder with .wav files exists.")
            # Handle the error gracefully, e.g., by creating dummy sound objects
            self.paddle_hit_sound = pygame.mixer.Sound(buffer=b'')
            self.wall_bounce_sound = pygame.mixer.Sound(buffer=b'')
            self.score_sound = pygame.mixer.Sound(buffer=b'')
        # ----------------------------------------

    def check_game_over(self):
        if self.player_score >= self.winning_score:
            self.game_over = True
            self.winner = "Player Wins!"
        elif self.ai_score >= self.winning_score:
            self.game_over = True
            self.winner = "AI Wins!"

    def reset_game(self, winning_score):
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.winner = ""
        self.winning_score = winning_score
        self.ball.reset()

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if not self.game_over:
            move_event = self.ball.move()
            if move_event == "wall_bounce":
                self.wall_bounce_sound.play()

            collision_event = self.ball.check_collision(self.player, self.ai)
            if collision_event == "paddle_hit":
                self.paddle_hit_sound.play()

            if self.ball.x <= 0:
                self.ai_score += 1
                self.score_sound.play()
                self.ball.reset()
            elif self.ball.x >= self.width:
                self.player_score += 1
                self.score_sound.play()
                self.ball.reset()

            self.ai.auto_track(self.ball, self.height)
            self.check_game_over()

    def render(self, screen):
        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw score
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))

        if self.game_over:
            # Display winner text
            font = pygame.font.SysFont("Arial", 50)
            text = font.render(self.winner, True, WHITE)
            text_rect = text.get_rect(center=(self.width / 2, self.height / 2 - 60))
            screen.blit(text, text_rect)

            # Display replay instructions
            small_font = pygame.font.SysFont("Arial", 22)
            replay_text1 = small_font.render("Press (3) for Best of 3", True, WHITE)
            replay_text2 = small_font.render("Press (5) for Best of 5", True, WHITE)
            replay_text3 = small_font.render("Press (7) for Best of 7", True, WHITE)
            replay_text4 = small_font.render("Press (ESC) to Exit", True, WHITE)

            screen.blit(replay_text1, (self.width / 2 - replay_text1.get_width() / 2, self.height / 2 + 10))
            screen.blit(replay_text2, (self.width / 2 - replay_text2.get_width() / 2, self.height / 2 + 40))
            screen.blit(replay_text3, (self.width / 2 - replay_text3.get_width() / 2, self.height / 2 + 70))
            screen.blit(replay_text4, (self.width / 2 - replay_text4.get_width() / 2, self.height / 2 + 100))