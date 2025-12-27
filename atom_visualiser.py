import pygame
import sys
import math
import json
from slaters_rules import load_configs, slaters_rules_orbital_grouping, CONFIG_FILE

pygame.init()

# Load element data from JSON
ELEMENT_DATA_FILE = "element_data.json"

# Screen settings
WIDTH, HEIGHT = 1400, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Interactive Atom Viewer for Slater's Rules")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (70, 70, 70)
NUCLEUS_COLOR = (255, 150, 50)
SEARCH_BG = (40, 40, 40)
SEARCH_ACTIVE = (60, 60, 80)

# Orbital colors
ORBITAL_COLORS = {
    's': (65, 105, 225),   # Royal Blue
    'p': (50, 205, 50),    # Lime Green
    'd': (255, 165, 0),    # Orange
    'f': (148, 0, 211)     # Violet
}


def load_element_data(filepath):
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: Element data file '{filepath}' not found. Using empty data.")
        return {}
    except json.JSONDecodeError as e:
        print(f"Warning: Invalid JSON in '{filepath}': {e}. Using empty data.")
        return {}


ELEMENT_DATA = load_element_data(ELEMENT_DATA_FILE)

# Fonts
font_small = pygame.font.SysFont('Arial', 14)
font_superscript = pygame.font.SysFont('Arial', 10)  # Smaller font for superscripts
font_medium = pygame.font.SysFont('Arial', 18)
font_large = pygame.font.SysFont('Arial', 24)
font_title = pygame.font.SysFont('Arial', 32, bold=True)


def atomic_number_from_config(config):
    """Atomic number Z is the total electron count in the configuration list."""
    if not config:
        return 0
    return sum(count for _, _, count in config)


def render_config_with_superscripts(surface, config, x, y, max_width, color=LIGHT_GRAY):
    """
    Render electron configuration with proper superscripts by drawing smaller raised numbers.
    Returns the total height used.
    """
    current_x = x
    current_y = y
    line_height = 18
    start_x = x

    # First, render "Config: " label
    label = font_small.render("Config: ", True, color)
    surface.blit(label, (current_x, current_y))
    current_x += label.get_width()

    for i, (n, sub, count) in enumerate(config):
        # Create the orbital text (e.g., "2p")
        orbital_text = f"{n}{sub}"
        orbital_surface = font_small.render(orbital_text, True, color)

        # Create the superscript number
        sup_surface = font_superscript.render(str(count), True, color)

        # Calculate total width for this orbital
        orbital_width = orbital_surface.get_width() + sup_surface.get_width() + 5  # 5 for spacing

        # Check if we need to wrap to next line
        if current_x + orbital_width > start_x + max_width and current_x > start_x + 50:
            current_x = start_x + 50  # Indent continuation
            current_y += line_height

        # Draw the orbital text
        surface.blit(orbital_surface, (current_x, current_y))
        current_x += orbital_surface.get_width()

        # Draw the superscript (raised up)
        surface.blit(sup_surface, (current_x, current_y - 4))
        current_x += sup_surface.get_width() + 5  # Add spacing between orbitals

    return current_y - y + line_height  # Return total height used


class Electron:
    def __init__(self, x, y, n, subshell, index):
        self.x = x
        self.y = y
        self.n = n
        self.subshell = subshell
        self.index = index
        self.radius = 10
        self.color = ORBITAL_COLORS.get(subshell, WHITE)
        self.hover = False
        self.selected = False

    def draw(self, surface):
        # Outer glow when selected
        if self.selected:
            for i in range(3):
                alpha_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
                glow_radius = self.radius + 6 - i * 2
                glow_color = (*WHITE, 100 - i * 30)
                pygame.draw.circle(alpha_surface, glow_color, (self.radius * 2, self.radius * 2), glow_radius)
                surface.blit(alpha_surface, (int(self.x - self.radius * 2), int(self.y - self.radius * 2)))

        # Main electron body
        base_color = self.color
        if self.hover:
            base_color = tuple(min(255, c + 40) for c in self.color)

        # Draw main circle with gradient effect
        pygame.draw.circle(surface, base_color, (int(self.x), int(self.y)), self.radius)

        # Inner highlight (top-left)
        highlight_color = tuple(min(255, c + 80) for c in base_color)
        highlight_pos = (int(self.x - self.radius * 0.3), int(self.y - self.radius * 0.3))
        pygame.draw.circle(surface, highlight_color, highlight_pos, int(self.radius * 0.4))

        # Smaller bright spot
        bright_color = tuple(min(255, c + 120) for c in base_color)
        bright_pos = (int(self.x - self.radius * 0.35), int(self.y - self.radius * 0.35))
        pygame.draw.circle(surface, bright_color, bright_pos, int(self.radius * 0.2))

        # Outer ring
        ring_color = tuple(min(255, c + 30) for c in base_color)
        pygame.draw.circle(surface, ring_color, (int(self.x), int(self.y)), self.radius, 2)

    def contains_point(self, pos):
        dx = pos[0] - self.x
        dy = pos[1] - self.y
        return (dx * dx + dy * dy) <= (self.radius + 3) ** 2


class Nucleus:
    def __init__(self, center, radius=25):
        self.center = center
        self.radius = radius
        self.hover = False
        self.selected = False

    def draw(self, surface, Z):
        # Outer glow when selected
        if self.selected:
            for i in range(3):
                alpha_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
                glow_radius = self.radius + 8 - i * 3
                glow_color = (*NUCLEUS_COLOR, 100 - i * 30)
                pygame.draw.circle(alpha_surface, glow_color, (self.radius * 2, self.radius * 2), glow_radius)
                surface.blit(alpha_surface, (int(self.center[0] - self.radius * 2),
                                            int(self.center[1] - self.radius * 2)))

        # Draw nucleus with gradient
        for i in range(self.radius, 0, -1):
            color_val = int(255 - (i / self.radius) * 100)
            if self.hover:
                color_val = min(255, color_val + 20)
            color = (color_val, int(color_val * 0.6), int(color_val * 0.2))
            pygame.draw.circle(surface, color, self.center, i)

        # Draw atomic number
        z_text = font_large.render(str(Z), True, BLACK)
        z_rect = z_text.get_rect(center=self.center)
        surface.blit(z_text, z_rect)

    def contains_point(self, pos):
        dx = pos[0] - self.center[0]
        dy = pos[1] - self.center[1]
        return (dx * dx + dy * dy) <= self.radius ** 2


class Button:
    def __init__(self, x, y, width, height, text, color=GRAY):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover = False

    def draw(self, surface):
        color = self.color
        if self.hover:
            color = tuple(min(255, c + 30) for c in self.color)
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)

        text_surface = font_medium.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def contains_point(self, pos):
        return self.rect.collidepoint(pos)


class SearchBox:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.active = True  # Always active by default
        self.placeholder = "Search element..."

    def draw(self, surface):
        color = SEARCH_ACTIVE if self.active else SEARCH_BG
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)

        if self.text:
            text_surface = font_medium.render(self.text, True, WHITE)
        else:
            text_surface = font_medium.render(self.placeholder, True, GRAY)

        text_rect = text_surface.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        surface.blit(text_surface, text_rect)

        # Cursor
        if self.active:
            cursor_x = self.rect.x + 10 + font_medium.size(self.text)[0]
            pygame.draw.line(surface, WHITE, (cursor_x, self.rect.y + 5),
                             (cursor_x, self.rect.y + self.rect.height - 5), 2)

    def contains_point(self, pos):
        return self.rect.collidepoint(pos)

    def handle_key(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif event.key == pygame.K_RETURN:
            pass  # Don't deactivate on enter
        elif len(self.text) < 20:
            ch = event.unicode
            # Accept letters and digits
            if ch.isalnum():
                self.text += ch


class InfoPanel:
    def __init__(self, x, y, width, height, alpha=220):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.alpha = alpha
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)

    def draw(self, surface, element_name, config, selected_electron, nucleus_selected):
        # Clear the panel surface
        self.surface.fill((0, 0, 0, 0))

        # Background with transparency
        bg_color = (*DARK_GRAY, self.alpha)
        pygame.draw.rect(self.surface, bg_color, (0, 0, self.width, self.height), border_radius=10)
        pygame.draw.rect(self.surface, (*WHITE, 255), (0, 0, self.width, self.height), 2, border_radius=10)

        if element_name is None:
            # Placeholder text
            placeholder_title = font_title.render("No Element Selected", True, GRAY)
            self.surface.blit(placeholder_title, (10, 10))

            hint1 = font_medium.render("Select an element from the", True, GRAY)
            self.surface.blit(hint1, (10, 60))

            hint2 = font_medium.render("list on the left to begin", True, GRAY)
            self.surface.blit(hint2, (10, 85))

            hint3 = font_small.render("Search by name or atomic number.", True, LIGHT_GRAY)
            self.surface.blit(hint3, (10, 130))

            hint4 = font_small.render("Example: '6' => Z 60-69, '65' => Z 65", True, LIGHT_GRAY)
            self.surface.blit(hint4, (10, 150))
        else:
            # Element name
            title = font_title.render(element_name.capitalize(), True, WHITE)
            self.surface.blit(title, (10, 10))

            # Atomic number
            Z = atomic_number_from_config(config)
            z_info = font_medium.render(f"Atomic Number (Z): {Z}", True, WHITE)
            self.surface.blit(z_info, (10, 50))

            # Electron configuration with wrapping and proper superscripts
            config_height = render_config_with_superscripts(self.surface, config, 10, 80, self.width - 20)

            # Adjust the line position based on config height
            line_y = 80 + config_height + 5
            pygame.draw.line(self.surface, WHITE, (10, line_y), (self.width - 10, line_y), 1)

            # Show nucleus info or electron info
            content_start_y = line_y + 10
            if nucleus_selected:
                self._draw_nucleus_info(element_name, Z, content_start_y)
            elif selected_electron:
                self._draw_electron_info(selected_electron, config, Z, content_start_y)
            else:
                hint_text = font_medium.render("Click an electron or nucleus", True, GRAY)
                self.surface.blit(hint_text, (10, content_start_y))
                hint_text2 = font_medium.render("to see more information", True, GRAY)
                self.surface.blit(hint_text2, (10, content_start_y + 25))

        # Blit the transparent panel to the main surface
        surface.blit(self.surface, (self.x, self.y))

    def _draw_nucleus_info(self, element_name, Z, start_y):
        nucleus_title = font_large.render("Nucleus Information", True, NUCLEUS_COLOR)
        self.surface.blit(nucleus_title, (10, start_y))

        # Get element data
        if element_name in ELEMENT_DATA:
            data = ELEMENT_DATA[element_name]
            symbol = data["symbol"]
            mass_number = data["mass_number"]
            radioactive = data.get("radioactive", False)
            neutrons = mass_number - Z

            symbol_text = font_medium.render(f"Symbol: {symbol}", True, WHITE)
            self.surface.blit(symbol_text, (10, start_y + 35))

            protons_text = font_medium.render(f"Protons: {Z}", True, (255, 150, 150))
            self.surface.blit(protons_text, (10, start_y + 60))

            neutrons_text = font_medium.render(f"Neutrons: {neutrons}", True, (150, 150, 255))
            self.surface.blit(neutrons_text, (10, start_y + 85))

            mass_text = font_medium.render(f"Mass Number: {mass_number}", True, LIGHT_GRAY)
            self.surface.blit(mass_text, (10, start_y + 110))

            # Choose note based on radioactivity
            note = "(Radioactive. Most stable isotope)" if radioactive else "(Most common isotope)"
            note_text = font_small.render(note, True, GRAY)
            self.surface.blit(note_text, (10, start_y + 135))

        else:
            protons_text = font_medium.render(f"Protons: {Z}", True, (255, 150, 150))
            self.surface.blit(protons_text, (10, start_y + 35))

            no_data = font_small.render("Additional data not available", True, GRAY)
            self.surface.blit(no_data, (10, start_y + 65))

    def _draw_electron_info(self, electron, config, Z, start_y):
        e = electron
        orbital_text = font_large.render(f"Selected: {e.n}{e.subshell}", True,
                                        ORBITAL_COLORS[e.subshell])
        self.surface.blit(orbital_text, (10, start_y))

        # Calculate Zeff
        zeff = slaters_rules_orbital_grouping(config, e.n, e.subshell)
        zeff_text = font_large.render(f"Zeff = {zeff:.2f}", True, (100, 255, 100))
        self.surface.blit(zeff_text, (10, start_y + 35))

        # Shielding
        shielding = Z - zeff
        shield_text = font_medium.render(f"Shielding (σ): {shielding:.2f}", True, LIGHT_GRAY)
        self.surface.blit(shield_text, (10, start_y + 70))

        # Explanation
        exp_text = font_small.render("Click different electrons to compare", True, GRAY)
        self.surface.blit(exp_text, (10, start_y + 110))


class Legend:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, surface):
        # Background
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)

        title = font_medium.render("Orbital Types:", True, WHITE)
        surface.blit(title, (self.x + 10, self.y + 5))

        y_pos = self.y + 40
        for orbital, color in ORBITAL_COLORS.items():
            pygame.draw.circle(surface, color, (self.x + 20, y_pos), 10)

            # Add highlight to legend electrons too
            highlight_color = tuple(min(255, c + 80) for c in color)
            pygame.draw.circle(surface, highlight_color, (self.x + 17, y_pos - 3), 4)

            label = font_medium.render(f"{orbital} orbital", True, color)
            surface.blit(label, (self.x + 40, y_pos - 10))
            y_pos += 30


class AtomVisualiser:
    def __init__(self):
        self.configs = load_configs(CONFIG_FILE)
        self.element_names = sorted(self.configs.keys())
        self.filtered_elements = self.element_names[:]

        # Precompute atomic number (Z) for each element for numeric searching
        self.element_Z = {name: atomic_number_from_config(cfg) for name, cfg in self.configs.items()}

        self.current_element = None
        self.electrons = []
        self.selected_electron = None
        self.nucleus = None
        self.nucleus_selected = False
        self.center = (WIDTH // 2, HEIGHT // 2)
        self.scroll_offset = 0
        self.max_visible_elements = 18

        # Create search box
        self.search_box = SearchBox(10, 60, 180, 30)

        # Create scroll buttons
        self.scroll_up_btn = Button(10, 100, 180, 25, "▲ Scroll Up")
        self.scroll_down_btn = Button(10, HEIGHT - 40, 180, 25, "▼ Scroll Down")

        # Create element buttons
        self.element_buttons = []
        self.create_element_list()

        # Create info panel and legend
        self.info_panel = InfoPanel(WIDTH - 350, 10, 340, 320, alpha=220)
        self.legend = Legend(WIDTH - 170, HEIGHT - 175, 150, 150)

    def handle_resize(self, new_width, new_height):
        global WIDTH, HEIGHT
        WIDTH, HEIGHT = new_width, new_height

        self.center = (new_width // 2, new_height // 2)

        self.info_panel = InfoPanel(new_width - 350, 10, 340, 320, alpha=220)
        self.legend = Legend(new_width - 170, new_height - 175, 150, 150)

        # Move the scroll-down button to stay at the bottom
        self.scroll_down_btn = Button(10, new_height - 40, 180, 25, "▼ Scroll Down")

        self.create_element_list()
        self.build_atom()

    def create_element_list(self):
        self.element_buttons = []

        top = self.scroll_up_btn.rect.bottom + 10
        bottom = self.scroll_down_btn.rect.top - 10

        available_height = bottom - top
        element_height = 32
        self.max_visible_elements = max(1, available_height // element_height)

        visible_elements = self.filtered_elements[self.scroll_offset:self.scroll_offset + self.max_visible_elements]

        current_y = top
        for element in visible_elements:
            btn = Button(10, current_y, 180, 28, element.capitalize())
            if element == self.current_element:
                btn.color = (100, 150, 100)
            self.element_buttons.append((btn, element))
            current_y += element_height

    def filter_elements(self):
        search_text = self.search_box.text.strip().lower()

        if not search_text:
            self.filtered_elements = self.element_names[:]
        elif search_text.isdigit():
            # Numeric search by atomic number:
            # "6" => 60-69, "65" => only 65
            if len(search_text) == 1:
                d = int(search_text)
                lo, hi = d * 10, d * 10 + 9
                self.filtered_elements = [
                    e for e in self.element_names
                    if lo <= self.element_Z.get(e, 0) <= hi
                ]
            else:
                target = int(search_text)
                self.filtered_elements = [
                    e for e in self.element_names
                    if self.element_Z.get(e, 0) == target
                ]
        else:
            # Text search by element name substring
            self.filtered_elements = [e for e in self.element_names if search_text in e]

        self.scroll_offset = 0
        self.create_element_list()

    def build_atom(self):
        if self.current_element is None:
            self.electrons = []
            self.nucleus = None
            return

        self.electrons = []
        config = self.configs[self.current_element]

        # Create nucleus
        self.nucleus = Nucleus(self.center)

        # Group orbitals by principal quantum number
        shells = {}
        for n, subshell, count in config:
            if n not in shells:
                shells[n] = []
            shells[n].append((subshell, count))

        # Calculate shell radii
        base_radius = 50
        radius_increment = 60

        # Place electrons on shells
        for n in sorted(shells.keys()):
            shell_radius = base_radius + (n - 1) * radius_increment
            total_electrons = sum(count for _, count in shells[n])
            angle_step = (2 * math.pi) / max(total_electrons, 1)
            current_angle = 0

            for subshell, count in shells[n]:
                for i in range(count):
                    x = self.center[0] + shell_radius * math.cos(current_angle)
                    y = self.center[1] + shell_radius * math.sin(current_angle)
                    electron = Electron(x, y, n, subshell, i)
                    self.electrons.append(electron)
                    current_angle += angle_step

        self.selected_electron = None
        self.nucleus_selected = False
        if self.nucleus:
            self.nucleus.selected = False

    def draw_atom(self, surface):
        if self.current_element is None:
            placeholder = font_large.render("Select an element to visualise", True, GRAY)
            placeholder_rect = placeholder.get_rect(center=self.center)
            surface.blit(placeholder, placeholder_rect)
            return

        config = self.configs[self.current_element]
        shells = set(n for n, _, _ in config)

        base_radius = 50
        radius_increment = 60

        # Draw shell circles
        for n in shells:
            shell_radius = base_radius + (n - 1) * radius_increment
            pygame.draw.circle(surface, DARK_GRAY, self.center, shell_radius, 1)
            label = font_small.render(f"n={n}", True, GRAY)
            surface.blit(label, (self.center[0] + shell_radius + 5, self.center[1] - 25))

        # Draw nucleus
        Z = atomic_number_from_config(config)
        if self.nucleus:
            self.nucleus.draw(surface, Z)

        # Draw electrons
        for electron in self.electrons:
            electron.draw(surface)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            # Check scroll buttons
            if self.scroll_up_btn.contains_point(pos):
                if self.scroll_offset > 0:
                    self.scroll_offset -= 1
                    self.create_element_list()
                return

            if self.scroll_down_btn.contains_point(pos):
                if self.scroll_offset < len(self.filtered_elements) - self.max_visible_elements:
                    self.scroll_offset += 1
                    self.create_element_list()
                return

            # Check element buttons
            for btn, element in self.element_buttons:
                if btn.contains_point(pos):
                    self.current_element = element
                    self.create_element_list()
                    self.build_atom()
                    return

            # Check nucleus
            if self.nucleus and self.nucleus.contains_point(pos):
                if self.selected_electron:
                    self.selected_electron.selected = False
                    self.selected_electron = None
                self.nucleus.selected = True
                self.nucleus_selected = True
                return

            # Check electrons
            for electron in self.electrons:
                if electron.contains_point(pos):
                    if self.selected_electron:
                        self.selected_electron.selected = False
                    if self.nucleus:
                        self.nucleus.selected = False
                    self.nucleus_selected = False
                    electron.selected = True
                    self.selected_electron = electron
                    return

        elif event.type == pygame.KEYDOWN:
            # Search box is always active, so always handle keys
            self.search_box.handle_key(event)
            self.filter_elements()

        elif event.type == pygame.MOUSEWHEEL:
            if event.y > 0 and self.scroll_offset > 0:
                self.scroll_offset -= 1
                self.create_element_list()
            elif event.y < 0 and self.scroll_offset < len(self.filtered_elements) - self.max_visible_elements:
                self.scroll_offset += 1
                self.create_element_list()

    def update(self):
        pos = pygame.mouse.get_pos()

        self.scroll_up_btn.hover = self.scroll_up_btn.contains_point(pos)
        self.scroll_down_btn.hover = self.scroll_down_btn.contains_point(pos)

        for btn, _ in self.element_buttons:
            btn.hover = btn.contains_point(pos)

        for electron in self.electrons:
            electron.hover = electron.contains_point(pos)

        if self.nucleus:
            self.nucleus.hover = self.nucleus.contains_point(pos)

    def draw(self, surface):
        surface.fill(BLACK)

        # Draw title
        title = font_title.render("Atom Visualiser - Slater's Rules", True, WHITE)
        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

        # Draw element list section
        list_title = font_medium.render("Select Element:", True, WHITE)
        surface.blit(list_title, (10, 30))

        self.search_box.draw(surface)
        self.scroll_up_btn.draw(surface)
        self.scroll_down_btn.draw(surface)
        for btn, _ in self.element_buttons:
            btn.draw(surface)

        # Draw atom
        self.draw_atom(surface)

        # Draw info panel
        config = self.configs.get(self.current_element) if self.current_element else None
        self.info_panel.draw(surface, self.current_element, config, self.selected_electron, self.nucleus_selected)

        # Draw legend
        self.legend.draw(surface)

        # Instructions
        instructions = font_small.render(
            "Use mouse wheel or buttons to scroll elements | Click electrons or nucleus for information",
            True, GRAY
        )
        surface.blit(instructions, (WIDTH // 2 - instructions.get_width() // 2, HEIGHT - 20))


def main():
    global screen, WIDTH, HEIGHT  # so we can update them
    clock = pygame.time.Clock()
    visualiser = AtomVisualiser()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                visualiser.handle_resize(WIDTH, HEIGHT)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                else:
                    visualiser.handle_event(event)
            else:
                visualiser.handle_event(event)

        visualiser.update()
        visualiser.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()