import framebuf
import engine.core.config as EngineConfig
import hardware.ioconfig as IOConfig
import graphics.graphicsconfig as GraphicsConfig
from hardware.lcd import LCD
from hardware.spi import SPIHandler
from hardware.scanners import Scanners
from hardware.sd import SD
from hardware.buttons import Buttons
from engine.core.container import HandlerContainer
from engine.core.rfid import RFIDProcessor


class GameContext:
    def __init__(self, block=None, mode=None, kind="full") -> None:

        # this isn't really 'minimal' per say rn
        if kind in ["full", "minimal"]:
            self.engine_config = EngineConfig.load_config(mode)
            self.io_config = IOConfig.load_config()
            if block is None:
                self.pool = bytearray(76800)
                self.graphics_config = GraphicsConfig.load_config(self.pool)
            else:
                self.graphics_config = GraphicsConfig.load_config(
                    block["view"][block["lcd_size"] :]
                )

            # not super clean, but better than passing in configs to constructors
            if self.io_config.lcd.bpp != self.graphics_config.textures["normal_bpp"]:
                raise ValueError("graphics and io configs bpp must match, check both")

            buffer_size = (
                self.io_config.lcd.resx
                * self.io_config.lcd.resy
                * self.io_config.lcd.bpp
                // 8
            )
            if block is None:
                self.buffer = bytearray(buffer_size)
            else:
                self.buffer = memoryview(block["view"][:buffer_size])
            self.framebuf = framebuf.FrameBuffer(
                self.buffer,
                self.io_config.lcd.resx,
                self.io_config.lcd.resy,
                framebuf.RGB565,
            )

            self.mv = memoryview(self.buffer)
            self.spi_handler = SPIHandler(self.io_config)
            self.lcd = LCD(self.spi_handler, self.io_config, self.mv)

        if kind in ["full"]:
            self.sd = SD(self.spi_handler, self.io_config)
            if self.sd.error is not None:
                raise self.sd.error

            self.scanners = Scanners(self.spi_handler, self.io_config)
            self.buttons = Buttons(self.io_config)

            self.handlers = HandlerContainer(self.engine_config)
            self.rfid_processor = RFIDProcessor(self.scanners, self.engine_config)
