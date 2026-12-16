NAME_MAX_LENGTH = 124
PHONE_MAX_LENGTH = 12
ABOUT_MAX_LENGTH = 256
USERS_PER_PAGE = 12

# Телефон хранится в одном формате: +7XXXXXXXXXX.
PHONE_PATTERN = r'^(\+7|8)\d{10}$'
PHONE_PREFIX = '+7'

AVATAR_SIZE = 256
AVATAR_FONT_SIZE = 128
AVATAR_TEXT_COLOR = (255, 255, 255)
AVATAR_BACKGROUND_COLORS = (
    (94, 129, 172),
    (129, 161, 193),
    (143, 188, 187),
    (163, 190, 140),
    (180, 142, 173),
    (208, 135, 112),
    (191, 97, 106),
    (110, 110, 140),
)

FILTER_OWNERS_OF_FAVORITES = 'owners-of-favorite-projects'
FILTER_OWNERS_OF_PARTICIPATING = 'owners-of-participating-projects'
FILTER_INTERESTED_IN_MINE = 'interested-in-my-projects'
FILTER_PARTICIPANTS_OF_MINE = 'participants-of-my-projects'
