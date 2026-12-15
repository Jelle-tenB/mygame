import pygame


class StartMenuScreen:
    def __init__(self, width, height):
        center_x = width / 2
        self.new_game_button = pygame.Rect(
            center_x - 40, height / 4 + 10, 80, 30,
        )
        self.continue_button = pygame.Rect(
            center_x - 40, height / 4 + 50, 80, 30,
        )

    def draw(self, context):
        display = context.display
        display.blit(context.background, (0, 0))
        # Main menu title.
        display.blit(
            context.font.render('Main Menu', True, (1, 1, 1)),
            (context.width / 2 - 38, context.height / 4 - 10),
        )

        # New Game button.
        pygame.draw.rect(display, (100, 255, 100), self.new_game_button)
        display.blit(
            context.font.render('New Game', True, (1, 1, 1)),
            (context.width / 2 - 38, context.height / 4 + 15),
        )

        # Continue button is disabled when there is no saved game.
        continue_color = (
            (100, 255, 100) if context.session.saved else (100, 100, 100)
        )
        pygame.draw.rect(display, continue_color, self.continue_button)
        display.blit(
            context.font.render('Continue', True, (1, 1, 1)),
            (context.width / 2 - 38, context.height / 4 + 55),
        )

    def handle_event(self, event, context):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return None

        mouse_pos = context.game_position(event.pos)
        # Start a new game.
        if self.new_game_button.collidepoint(mouse_pos):
            return "play"
        # Continue from the saved game.
        if self.continue_button.collidepoint(mouse_pos): #noqa
            if context.session.saved:
                context.session.load_save()
                return "shop"
        return None
