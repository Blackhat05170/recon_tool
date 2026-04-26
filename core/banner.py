BANNER = r"""
 ____  _            _      ____                           
| __ )| | __ _  ___| | __ |  _ \ ___  ___ ___  _ __      
|  _ \| |/ _` |/ __| |/ / | |_) / _ \/ __/ _ \| '_ \     
| |_) | | (_| | (__|   <  |  _ <  __/ (_| (_) | | | |    
|____/|_|\__,_|\___|_|\_\ |_| \_\___|\___\___/|_| |_|    
"""

BOOT_MESSAGES = [
    "loading core modules",
    "loading plugins",
    "initializing AI engine",
    "BLACK_RECON READY",
    "AUTONOMOUS MODE AVAILABLE",
]


def print_startup_banner():
    print(BANNER)
    for message in BOOT_MESSAGES:
        print(f"[boot] {message}")
