import random

AFG_PREFIXES = [
    "103.216",
    "103.224",
    "103.245",
    "43.224",
    "182.160"
]

def generate_imei():
    return ''.join(str(random.randint(0, 9)) for _ in range(15))

def generate_mac():
    return ":".join(f"{random.randint(0,255):02X}" for _ in range(6))

def generate_ip():
    prefix = random.choice(AFG_PREFIXES)
    return f"{prefix}.{random.randint(0,255)}.{random.randint(1,254)}"