import pygame

HIGHLIGHT = (100, 160, 210)
SHADOW = (40, 100, 150)
TEXT_COLOR = (255, 255, 255)

class Button:
    def __init__(self, x, y, width, height, text, font_size=25,
                 bg_color=(42, 82, 190), hover_color=(100, 149, 237), text_color = TEXT_COLOR, border_radius=12):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_radius = border_radius
        self.font = pygame.font.SysFont('Cooper', font_size)
        self.text_surface = self.font.render(text, True, self.text_color)
        self.text_rect = self.text_surface.get_rect(center = self.rect.center)
        self.state = "Normal"
        self.clicked = False
        self.enabled = True

    def draw (self, window):
        if not self.enabled:
            color = (150, 150, 150) #disabled gray
        else:
            color = self.hover_color if self.is_hovered() else self.bg_color
        pygame.draw.rect(window, color, self.rect, border_radius=self.border_radius)

        # Add 3D effect
        x, y, w, h = self.rect
        if not self.clicked:
            #Raised button
            pygame.draw.line(window, HIGHLIGHT, (x, y), (x + w, y), 3)
            pygame.draw.line(window, HIGHLIGHT, (x, y), (x, y + h), 3)
            pygame.draw.line(window, SHADOW, (x, y + h), (x + w, y + h), 3)
            pygame.draw.line(window, SHADOW, (x + w, y), (x + w, y + h), 3)

        else:
            pygame.draw.line(window, SHADOW, (x, y), (x + w, y), 3)  # top
            pygame.draw.line(window, SHADOW, (x, y), (x, y + h), 3)  # left
            pygame.draw.line(window, HIGHLIGHT, (x, y + h), (x + w, y + h), 3)  # bottom
            pygame.draw.line(window, HIGHLIGHT, (x + w, y), (x + w, y + h), 3)  # right


        draw_gradient_rect(window, self.rect, (90, 150, 250), (40, 80, 160))

        window.blit(self.text_surface, self.text_rect)


    def is_clicked(self, event):
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.clicked = True
                self.bg_color = self.hover_color
                return True

        # Reset clicked when mouse up
        if event.type == pygame.MOUSEBUTTONUP:
            self.clicked = False

        return False



    def is_hovered(self):
        mouse_pos = pygame.mouse.get_pos()
        return self.rect.collidepoint(mouse_pos)


def draw_gradient_rect(window, rect, top_color, bottom_color):
    x, y, w, h = rect
    for i in range(h):
        ratio = i / h
        r = top_color[0] * (1 - ratio) + bottom_color[0] * ratio
        g = top_color[1] * (1 - ratio) + bottom_color[1] * ratio
        b = top_color[2] * (1 - ratio) + bottom_color[2] * ratio
        pygame.draw.line(window, (int(r), int(g), int(b)), (x, y + i), (x + w, y + i))
