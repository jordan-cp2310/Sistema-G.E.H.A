import hashlib

def proteger_clave(clave):
    return hashlib.sha256(clave.encode()).hexdigest()


def comprobar_clave(clave, clave_guardada):
    return proteger_clave(clave) == clave_guardada