"""Small CPU renderer: the mark of vekor, lighting, depth and Unicode Braille.

No terminal I/O or dependencies live here. One cached mesh is projected into a
bounded 2 × 4 dot grid; the view owns colors and writes the resulting cells.
"""

from dataclasses import dataclass
from functools import lru_cache
import math

FRAME_SECONDS = 1 / 30
SPIN_SECONDS = 4.8
# First the pieces arrive one by one; then the mark turns, and a highlight crosses it as it settles.
BUILD_SECONDS = 1.9
GLINT_START = .8
MAX_COLUMNS, MAX_ROWS = 36, 16
GRID = 112
EXTENT = 1.05
STEP = EXTENT * 2 / (GRID - 1)
DOT_BITS = ((1, 8), (2, 16), (4, 32), (64, 128))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def polygon(x, y, vertices):
    inside = False
    previous = vertices[-1]
    for point in vertices:
        ax, ay = previous
        bx, by = point
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            inside = not inside
        previous = point
    return inside


# One arm is built from blocks (the code), the other is the finished object. y grows down.
BLOCKS = (((-.90, -.80), (-.42, -.80), (-.42, -.47), (-.90, -.47)),
          ((-.73, -.40), (-.25, -.40), (-.25, -.07), (-.73, -.07)),
          ((-.57, 0.0), (-.12, 0.0), (-.12, .33), (-.57, .33)),
          ((-.40, .40), (-.15, .40), (-.31, .80), (-.40, .80)))
ARM = ((.42, -.80), (.90, -.80), (.24, .80), (-.24, .80))
ARM_PIECE = 5


def piece(x, y):
    """0 nothing, 1 to 4 the blocks from the bottom up, 5 the arm."""
    if polygon(x, y, ARM):
        return ARM_PIECE
    return next((4 - i for i, block in enumerate(BLOCKS) if polygon(x, y, block)), 0)


def material(x, y):
    """1 is the text color, 2 the brand color."""
    number = piece(x, y)
    return 0 if not number else 1 if number == ARM_PIECE else 2


def arrival(number, build):
    """Where a piece is while the mark is built: (dx, dy), or None before it shows up. build goes from 0 to 1."""
    t = (build - (number - 1) * .16) / .30
    if t <= 0:
        return None
    left = (1 - min(1.0, t)) ** 3
    return (.35 * left, -.85 * left) if number == ARM_PIECE else (0.0, -.75 * left)


@lru_cache(maxsize=4)
def flat_symbol(columns, rows, ascii_only=False):
    """Static block/ASCII fallback derived from the same vector mark."""
    scale = min((columns * 2 - 3) / 2.12, (rows * 4 - 3) / 2.12)
    lines = []
    for row in range(rows):
        line = []
        for col in range(columns):
            top, bottom = False, False
            for dy in range(4):
                for dx in range(2):
                    x = (col * 2 + dx - columns) / scale
                    y = (row * 4 + dy - rows * 2) / scale
                    if material(x, y):
                        if dy < 2:
                            top = True
                        else:
                            bottom = True
            line.append('#' if ascii_only and (top or bottom) else ' ' if ascii_only else
                        '█' if top and bottom else '▀' if top else '▄' if bottom else ' ')
        lines.append(''.join(line))
    return tuple(lines)


@lru_cache(maxsize=1)
def mesh():
    """Cache a bevelled, double-sided relief and side walls once per process."""
    materials = [material(col * STEP - EXTENT, row * STEP - EXTENT)
                 for row in range(GRID) for col in range(GRID)]
    distance = [GRID if m else 0.0 for m in materials]
    # Two chamfer passes approximate distance to the silhouette's boundary.
    for reverse in (False, True):
        indices = range(GRID * GRID - 1, -1, -1) if reverse else range(GRID * GRID)
        for i in indices:
            if not materials[i]:
                continue
            row, col = divmod(i, GRID)
            offsets = ((1, 0), (0, 1), (1, 1), (-1, 1)) if reverse else (
                (-1, 0), (0, -1), (-1, -1), (1, -1))
            for dx, dy in offsets:
                if 0 <= col + dx < GRID and 0 <= row + dy < GRID:
                    distance[i] = min(distance[i], distance[i + dy * GRID + dx]
                                      + (math.sqrt(2) if dx and dy else 1))
    result = []
    for row in range(1, GRID - 1):
        for col in range(1, GRID - 1):
            i = row * GRID + col
            if not materials[i]:
                continue
            x, y = col * STEP - EXTENT, row * STEP - EXTENT
            number = piece(x, y)
            gx = distance[i + 1] - distance[i - 1]
            gy = distance[i + GRID] - distance[i - GRID]
            length = math.hypot(gx, gy) or 1
            edge = max(0.0, 1.0 - distance[i] * STEP / .065)
            nz = math.sqrt(1 - edge * edge)
            z = .065 + .065 * nz
            nx, ny = -gx / length * edge, -gy / length * edge
            for sign in (-1, 1):
                result.append((x, y, z * sign, nx, ny, nz * sign, materials[i] == 2, number))
            if distance[i] <= 1.5:
                for z in (-.06, 0, .06):
                    result.append((x, y, z, -gx / length, -gy / length, 0, materials[i] == 2, number))
    return tuple(result)


@dataclass(frozen=True)
class Cell:
    glyph: str
    shade: int = 0
    accent: bool = False


@lru_cache(maxsize=4)
def small_mark(columns, rows):
    """The mark at rest where there are few dots: every block snapped to the dots, so all have the same size and gap."""
    pitch = max(3, round((rows * 4 - 3) / 2.12 * .4))
    width, lean, gap = round(pitch * 1.2), pitch * .42, 1 if pitch < 6 else 2
    top, left = (rows * 4 - pitch * 4 + gap) // 2, columns - round(pitch * 2.25)
    height, foot = pitch * 4 - gap, left + round(pitch * 1.65)

    def at(x, y):
        y -= top
        if not 0 <= y < height:
            return 0
        edge = foot + round((height - 1 - y) * 4 * lean / height)       # left side of the arm on this line
        if edge <= x < edge + width:
            return ARM_PIECE
        start = left + round(y // pitch * lean)
        return 1 if y % pitch < pitch - gap and start <= x < min(start + width, edge - 1) else 0

    lines = []
    for row in range(rows):
        line = []
        for column in range(columns):
            found = [(bit, at(column * 2 + dx, row * 4 + dy)) for dy, pair in enumerate(DOT_BITS) for dx, bit in enumerate(pair)]
            dots = [(bit, number) for bit, number in found if number]
            line.append(Cell(chr(0x2800 + sum(bit for bit, _ in dots)) if dots else ' ', 11 if dots else 0,
                             bool(dots) and sum(number < ARM_PIECE for _, number in dots) * 2 >= len(dots)))
        lines.append(tuple(line))
    return tuple(lines)


class Renderer:
    def frame(self, columns, rows, progress=1.0, build=1.0, glint=None):
        """build brings the pieces in; progress is the turn; glint is the position of a passing highlight."""
        if not (1 <= columns <= MAX_COLUMNS and 1 <= rows <= MAX_ROWS):
            raise ValueError('Graphic stage exceeds the bounded renderer.')
        progress = max(0.0, min(1.0, progress))
        if columns < 30 and progress >= 1 and build >= 1:
            return small_mark(columns, rows)
        moves = None if build >= 1 else {number: arrival(number, max(0.0, build)) for number in range(1, ARM_PIECE + 1)}
        phase = smooth(progress)
        angle = math.tau * phase if progress < 1 else 0.0
        tilt = math.sin(math.tau * phase) * .08 if progress < 1 else 0.0
        sy, cy = math.sin(angle), math.cos(angle)
        sx, cx = math.sin(tilt), math.cos(tilt)
        dot_columns, dot_rows = columns * 2, rows * 4
        scale = min((dot_columns - 3) / 2.12, (dot_rows - 3) / 2.12)
        # Foreshortened surfaces cover fewer dots; retain their side walls.
        coverage_threshold = min(.28, (STEP * scale) ** 2) * (.35 + .65 * abs(cy))
        depth_tolerance = STEP * 2 + abs(sy) / max(1.0, scale)
        depth = [-math.inf] * (dot_columns * dot_rows)
        shades = [0.0] * len(depth)
        coverage = [0.0] * len(depth)
        accents = [False] * len(depth)
        half_columns, half_rows = dot_columns / 2 - .5, dot_rows / 2 - .5
        step_scale = STEP * scale
        for x, y, z, nx, ny, nz, accent, number in mesh():
            if moves:
                if moves[number] is None:
                    continue
                x, y = x + moves[number][0], y + moves[number][1]
            normal_x, normal_z = nx * cy + nz * sy, -nx * sy + nz * cy
            normal_y, normal_z = ny * cx - normal_z * sx, ny * sx + normal_z * cx
            # The relief is a thin double-sided sheet: faces turned away are hidden by the
            # near side, so skip them before projecting. Side walls (normal_z near 0) stay.
            if normal_z < -.25:
                continue
            px, pz = x * cy + z * sy, -x * sy + z * cy
            py, pz = y * cx - pz * sx, y * sx + pz * cx
            perspective = 4.0 / (4.0 - pz)
            projected_x = half_columns + px * scale * perspective
            projected_y = half_rows + py * scale * perspective
            col, row = math.floor(projected_x), math.floor(projected_y)
            if not (-1 <= col < dot_columns and -1 <= row < dot_rows):
                continue
            fraction_x, fraction_y = projected_x - col, projected_y - row
            diffuse = -.40 * normal_x - .52 * normal_y + .75 * normal_z
            gloss = -.20 * normal_x - .30 * normal_y + .93 * normal_z
            light = .20 + (.63 * diffuse if diffuse > 0 else 0) + (.30 * gloss ** 18 if gloss > 0 else 0) \
                + (1 - abs(normal_z)) ** 2 * .18
            light = light if light < 1 else 1.0
            if glint is not None:
                light = min(1.0, light + .6 * max(0.0, 1 - abs(x + .45 * y - glint) / .22))
            # Distribute surface coverage across neighboring dots instead of
            # inflating every sample into an opaque L-shaped splat.
            area = step_scale * perspective
            area = area * area if area < 1 else 1.0
            i = row * dot_columns + col
            for c, r, i, weight in ((col, row, i, (1 - fraction_x) * (1 - fraction_y)),
                                    (col + 1, row, i + 1, fraction_x * (1 - fraction_y)),
                                    (col, row + 1, i + dot_columns, (1 - fraction_x) * fraction_y),
                                    (col + 1, row + 1, i + dot_columns + 1, fraction_x * fraction_y)):
                if weight and 0 <= c < dot_columns and 0 <= r < dot_rows:
                    known = depth[i]
                    if pz > known + depth_tolerance:
                        depth[i], shades[i], accents[i] = pz, light, accent
                        coverage[i] = area * weight
                    elif pz - known >= -depth_tolerance:
                        coverage[i] += area * weight
                        if pz > known:
                            depth[i], shades[i], accents[i] = pz, light, accent
        result = []
        for row in range(rows):
            line = []
            for col in range(columns):
                bits, light, count, accent_count = 0, 0.0, 0, 0
                for dy, pair in enumerate(DOT_BITS):
                    for dx, bit in enumerate(pair):
                        i = (row * 4 + dy) * dot_columns + col * 2 + dx
                        if coverage[i] >= coverage_threshold:
                            bits |= bit
                            light += shades[i]
                            count += 1
                            accent_count += accents[i]
                line.append(Cell(chr(0x2800 + bits) if bits else ' ',
                                 min(15, round(light / count * 15)) if count else 0,
                                 accent_count * 2 >= count if count else False))
            result.append(tuple(line))
        return tuple(result)


class WelcomeAnimation:
    """Visible-time clock; hidden panes pause and idle poses stop rendering."""
    opening_played = False  # Set by the startup screen once the user has watched the opening there.

    def __init__(self):
        self.renderer = Renderer()
        self.elapsed = SPIN_SECONDS if WelcomeAnimation.opening_played else 0.0
        self.previous = None
        self.cached_key = None
        self.cached_frame = None
        self.active = False

    def pause(self):
        self.previous = None
        self.active = False

    def settle(self):
        """Skip to the final pose, e.g. when the opening already played on the previous screen."""
        self.elapsed = SPIN_SECONDS
        self.pause()

    def staged(self, start, duration=0.0):
        """0..1 progress of an accompanying element; 1 whenever the mark is not moving."""
        if not self.active:
            return 1.0
        return 1.0 if duration <= 0 and self.elapsed >= start else 0.0 if duration <= 0 else smooth((self.elapsed - start) / duration)

    def replay(self):
        self.elapsed = 0.0
        self.previous = None
        self.cached_key = None

    def frame(self, columns, rows, now, reduced=False, editing=False):
        if reduced or editing:
            self.pause()
            if editing:
                self.elapsed = SPIN_SECONDS
            progress = 1.0
        else:
            if self.previous is not None:
                self.elapsed = min(SPIN_SECONDS, self.elapsed + max(0, now - self.previous))
            self.previous = now
            progress = self.elapsed / SPIN_SECONDS
            self.active = self.elapsed < SPIN_SECONDS
        key = (columns, rows, int(round(progress * SPIN_SECONDS / FRAME_SECONDS)))
        if key != self.cached_key:
            elapsed = min(SPIN_SECONDS, key[2] * FRAME_SECONDS)
            if elapsed < BUILD_SECONDS:
                self.cached_frame = self.renderer.frame(columns, rows, build=elapsed / BUILD_SECONDS)
            else:
                turn = (elapsed - BUILD_SECONDS) / (SPIN_SECONDS - BUILD_SECONDS)
                glint = -1.5 + 3.0 * (turn - GLINT_START) / (1 - GLINT_START) if GLINT_START <= turn < 1 else None
                self.cached_frame = self.renderer.frame(columns, rows, turn, glint=glint)
            self.cached_key = key
        return self.cached_frame
