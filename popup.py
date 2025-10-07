import ctypes

ctypes.windll.user32.MessageBoxW(
    0, "Hello from remote controller!", "Notification", 0x40
)
