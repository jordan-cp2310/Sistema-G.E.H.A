"""La protección de claves se mantiene separada de la lógica académica."""

import hashlib
import hmac
import secrets


ITERACIONES = 600_000


def proteger_clave(clave):
    if len(clave) < 8 or not clave.strip():
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    sal = secrets.token_hex(16)
    # Estas operaciones pertenecen al módulo de apoyo de seguridad.
    clave_en_bytes = clave.encode("utf-8")
    sal_en_bytes = bytes.fromhex(sal)
    resumen = hashlib.pbkdf2_hmac("sha256", clave_en_bytes, sal_en_bytes, ITERACIONES)
    return f"{ITERACIONES}${sal}${resumen.hex()}"


def comprobar_clave(clave, protegida):
    try:
        iteraciones, sal_hex, resumen = protegida.split("$")
        iteraciones = int(iteraciones)
        sal = bytes.fromhex(sal_hex)
        if not 1 <= iteraciones <= 2_000_000 or len(sal) != 16 or len(resumen) != 64:
            return False
    except (AttributeError, ValueError):
        return False
    clave_en_bytes = clave.encode("utf-8")
    candidato = hashlib.pbkdf2_hmac("sha256", clave_en_bytes, sal, iteraciones)
    return hmac.compare_digest(candidato.hex(), resumen)


class SeguridadPBKDF2:
    """Adaptador pequeño: mantiene el formato de claves de v1.1."""
    def proteger(self, clave):
        return proteger_clave(clave)

    def comprobar(self, clave, protegida):
        return comprobar_clave(clave, protegida)
