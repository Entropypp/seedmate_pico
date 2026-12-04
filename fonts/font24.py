from fonts.generated_font24 import FONT

class Font24:

    CHAR_WIDTH = 24
    CHAR_HEIGHT = 24

    @staticmethod
    def draw_char(lcd, ch, x, y, color):

        glyph = FONT.get(ch)

        if glyph is None:
            return

        for row in range(24):

            bits = glyph[row]

            for col in range(24):

                if bits & (
                    1 << (23 - col)
                ):

                    lcd.pixel(
                        x + col,
                        y + row,
                        color
                    )

    @classmethod
    def draw_text(
        cls,
        lcd,
        text,
        x,
        y,
        color
    ):

        dx = x

        for ch in text:

            cls.draw_char(
                lcd,
                ch,
                dx,
                y,
                color
            )

            dx += cls.CHAR_WIDTH