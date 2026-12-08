import asyncio
from pathlib import Path
import sys, pygame
import traceback

BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets"

async def init():
    pygame.init()
    try:
        size = (320, 240)
        screen = pygame.display.set_mode(size)
        speed = [2, 2]
        black = 0, 0, 0

        ball = pygame.image.load(str(resource_path("assets/intro_ball.webp")))
        ballrect = ball.get_rect()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

            ballrect = ballrect.move(speed)
            if ballrect.left < 0 or ballrect.right > size[0]:
                speed[0] = -speed[0]
            if ballrect.top < 0 or ballrect.bottom > size[1]:
                speed[1] = -speed[1]

            screen.fill(black)
            screen.blit(ball, ballrect)
            pygame.display.flip()
            await asyncio.sleep(1/60)
    except Exception:
            traceback.print_exc(file=sys.stderr)
            raise
    finally:
        pygame.display.quit()
        pygame.quit()

def resource_path(relative_path):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent

    return base_path / relative_path