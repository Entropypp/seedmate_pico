from fonts.generated_font16 import FONT

class Font16:

    @staticmethod
    def draw_char(
        lcd,
        ch,
        x,
        y,
        color
    ):

        glyph = FONT.get(ch)

        if glyph is None:
            return

        for row in range(16):

            bits = glyph[row]

            for col in range(16):

                if bits & (1 << (15 - col)):

                    lcd.pixel(
                        x + col,
                        y + row,
                        color
                    )

    @staticmethod
    def draw_text(
        lcd,
        text,
        x,
        y,
        color
    ):

        for i, ch in enumerate(text):

            Font16.draw_char(
                lcd,
                ch,
                x + i * 16,
                y,
                color
            )