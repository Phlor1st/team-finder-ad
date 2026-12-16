import random
from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from users.constants import (
    AVATAR_BACKGROUND_COLORS,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
)

FONT_PATH = (
    settings.BASE_DIR
    / 'static' / 'fonts' / 'Neue_Haas_Grotesk_Display_Pro_75_Bold.otf'
)


def get_font():
    try:
        return ImageFont.truetype(str(FONT_PATH), AVATAR_FONT_SIZE)
    except OSError:
        return ImageFont.load_default(size=AVATAR_FONT_SIZE)


def generate_avatar(name):
    """Аватарка: первая буква имени на однотонном фоне."""
    letter = (name[:1] or '?').upper()
    image = Image.new(
        'RGB',
        (AVATAR_SIZE, AVATAR_SIZE),
        random.choice(AVATAR_BACKGROUND_COLORS),
    )
    draw = ImageDraw.Draw(image)
    center = AVATAR_SIZE // 2
    draw.text(
        (center, center),
        letter,
        fill=AVATAR_TEXT_COLOR,
        font=get_font(),
        anchor='mm',
    )
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue(), name=f'avatar_{uuid4()}.png')
