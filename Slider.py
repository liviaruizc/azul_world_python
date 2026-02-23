import pygame

class Slider:
    def __init__(self, x, y, height, min_value=0, max_value=100):
        self.x = x
        self.y = y
        self.height = height
        self.width = 15
        self.min = min_value
        self.max = max_value
        self.value = 5
        self.range = self.max - self.min


        self.knob_radius = 15
        self.knob_center = [x + self.width // 2, y + height // 2]
        self.knob_height = 20
        self.track_rect = pygame.Rect(x, y, self.width, self.height)

        self.held = False

    def check_pressed(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            dx = mouse_x - self.knob_center[0]
            dy = mouse_y - self.knob_center[1]
            if dx * dx + dy * dy <= self.knob_radius * self.knob_radius:
                self.held = True
                return True
        return False

    def check_released(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.held = False
            return True
        return False

    def check_dragged(self, event):
        if self.held and event.type == pygame.MOUSEMOTION:
            mouse_y = event.pos[1]
            clamped_y = max(self.y + self.knob_radius, min(mouse_y, self.y + self.height - self.knob_height))
            self.knob_center[1] = clamped_y
            self.update_value()
            return True
        return False

    def update_value(self):
        relative_y = self.knob_center[1] - self.y - self.knob_radius
        range_pixels = self.height - 2 * self.knob_radius
        self.value = self.max - (relative_y / range_pixels) * (self.max - self.min)
        return self.value

    def draw(self, surface):

        #Track
        track_radius = self.width // 2
        track_center = self.x + self.width // 2
        pygame.draw.rect(surface, (0, 0, 128), self.track_rect, border_radius=track_radius)

        #Inner shadow
        inner_track = self.track_rect.inflate(-4, -4)
        pygame.draw.rect(surface, (137, 207, 240), inner_track, border_radius=track_radius)

        #Knob
        knob_radius = self.knob_radius
        knob_center = (self.knob_center[0], self.knob_center[1])
        pygame.draw.circle(surface,(100, 100, 255), knob_center, knob_radius) #knob

    def get_value(self):
        return self.value

    def is_held(self):
        return self.held